#!/usr/bin/env Rscript

suppressPackageStartupMessages(library(ape))

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 1L) stop("Usage: build_truth_assets.R REPOSITORY_ROOT")
repo <- normalizePath(args[[1]], mustWork = TRUE)
source(file.path(repo, "oracle", "graph_contraction", "oracle_utils.R"))

tree <- read.tree(file.path(repo, "benchmark", "reference_tree", "benchmark.species_tree.nwk"))
if (is.rooted(tree)) tree <- unroot(tree)
frozen <- freeze_full_tree_identity(tree, tree_semantics = "unrooted")
axis <- frozen$identity_tbl
namespace <- read.delim(file.path(repo, "benchmark", "reference_tree", "branch_namespace.tsv"), check.names = FALSE)
label_to_coordinate <- setNames(namespace$coordinate_id, namespace$full_tree_edge_label)
label_to_split <- setNames(namespace$canonical_split_key, namespace$full_tree_edge_label)

build_one <- function(scenario_id, protocol_file, truth_file, composite_file) {
  protocol <- read.delim(protocol_file, check.names = FALSE, na.strings = character(0))
  state <- init_graph_state(axis, frozen$root_label, tree_semantics = "unrooted")
  truth_rows <- list()
  composite_rows <- list()

  for (i in seq_len(nrow(protocol))) {
    if (nzchar(protocol$deleted_taxon[[i]])) {
      state <- delete_tip_once(state, protocol$deleted_taxon[[i]])$state
    }
    classification <- state_to_classification(state, axis)

    groups <- list()
    for (edge_i in seq_len(nrow(state$edges))) {
      members <- sort(unique(as.character(state$edges$member_ids[[edge_i]])))
      if (length(members) < 2L) next
      member_coordinates <- unname(label_to_coordinate[members])
      composite_id <- paste(sort(member_coordinates), collapse = "|")
      groups[[composite_id]] <- members
      composite_rows[[length(composite_rows) + 1L]] <- data.frame(
        scenario_id = scenario_id,
        step_id = protocol$step_id[[i]],
        composite_id = composite_id,
        composite_members = paste(sort(member_coordinates), collapse = ","),
        primitive_edge_labels = paste(members, collapse = ","),
        composite_value = format(state$edges$branch_length[[edge_i]], digits = 15, scientific = FALSE, trim = TRUE),
        endpoint_1 = state$edges$parent_label[[edge_i]],
        endpoint_2 = state$edges$child_label[[edge_i]],
        stringsAsFactors = FALSE
      )
    }

    for (edge_label in axis$branch_id) {
      state_value <- classification$line[[edge_label]]
      state_name <- if (state_value %in% c("NA_FUSE", "NA_STRUCT")) state_value else "OBSERVED_PRIMITIVE"
      matching_group <- names(Filter(function(x) edge_label %in% x, groups))
      truth_rows[[length(truth_rows) + 1L]] <- data.frame(
        scenario_id = scenario_id,
        step_id = protocol$step_id[[i]],
        coordinate_id = unname(label_to_coordinate[[edge_label]]),
        canonical_split_key = unname(label_to_split[[edge_label]]),
        state = state_name,
        expected_value = if (state_name == "OBSERVED_PRIMITIVE") state_value else "NA",
        composite_id = if (length(matching_group)) matching_group[[1]] else "",
        composite_members = if (length(matching_group)) paste(sort(unname(label_to_coordinate[groups[[matching_group[[1]]]]])), collapse = ",") else "",
        deleted_taxon = protocol$deleted_taxon[[i]],
        retained_taxa = protocol$retained_taxa[[i]],
        stringsAsFactors = FALSE
      )
    }
  }

  write.table(do.call(rbind, truth_rows), truth_file, sep = "\t", quote = FALSE, row.names = FALSE, na = "NA")
  write.table(do.call(rbind, composite_rows), composite_file, sep = "\t", quote = FALSE, row.names = FALSE, na = "NA")
}

build_one(
  "global_pruning",
  file.path(repo, "benchmark", "global_pruning", "deletion_protocol.tsv"),
  file.path(repo, "oracle", "primitive_truth_tables", "global_truth.tsv"),
  file.path(repo, "oracle", "composite_ledgers", "global_composites.tsv")
)
build_one(
  "local_pruning",
  file.path(repo, "benchmark", "local_pruning", "deletion_protocol.tsv"),
  file.path(repo, "oracle", "primitive_truth_tables", "local_truth.tsv"),
  file.path(repo, "oracle", "composite_ledgers", "local_composites.tsv")
)
