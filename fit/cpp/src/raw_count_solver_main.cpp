#include "raw_count_solver.hpp"

#ifdef _OPENMP
#include <omp.h>
#endif

const char *const METRIC_NAMES[MAX_METRICS] = {
    "instructions:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
    "l1i_tlb:u",
    "l1i_tlb_refill:u",
    "l2i_cache:u",
    "l2i_cache_refill:u",
    "l2i_tlb:u",
    "l2i_tlb_refill:u",
    "l1d_cache:u",
    "l1d_cache_refill:u",
    "l1d_tlb:u",
    "l1d_tlb_refill:u",
    "l2d_cache:u",
    "l2d_cache_refill:u",
    "l2d_tlb:u",
    "l2d_tlb_refill:u",
    "ll_cache:u",
    "ll_cache_miss:u",
};

const char *const ALL_METRIC_KEYS[N_ALL_METRICS] = {
    "cpu-cycles:u",
    "instructions:u",
    "br_retired:u",
    "br_mis_pred:u",
    "l1i_cache:u",
    "l1i_cache_refill:u",
    "l1i_tlb:u",
    "l1i_tlb_refill:u",
    "l2i_cache:u",
    "l2i_cache_refill:u",
    "l2i_tlb:u",
    "l2i_tlb_refill:u",
    "l1d_cache:u",
    "l1d_cache_refill:u",
    "l1d_tlb:u",
    "l1d_tlb_refill:u",
    "l2d_cache:u",
    "l2d_cache_refill:u",
    "l2d_tlb:u",
    "l2d_tlb_refill:u",
    "ll_cache:u",
    "ll_cache_miss:u",
};

SearchCfg SCFG = {
    .max_templates   = 100,
    .seed_beam       = 96,
    .beam_size       = 128,
    .expand_per_state= 48,
    .max_nnls_iter   = 8000,
    .tolerance       = 0.01,
    .top_k           = 50,
    .threads         = 128,
    .continue_after_feasible_depths = 0,
};

Candidate g_cands[MAX_CANDS];
int g_ncands = 0;
int g_dim = 0;
int g_active_idx[MAX_METRICS];
double g_target_raw[MAX_METRICS];
double g_metric_scale[MAX_METRICS];
Sig *g_seen = NULL;
int g_seen_used = 0;
Result g_topk[MAX_TOP_K];
int g_ntopk = 0;
Result g_beam[MAX_BEAM];
int g_nbeam = 0;

int metric_name_index(const char *name) {
    for (int i = 0; i < MAX_METRICS; i++) {
        if (strcmp(METRIC_NAMES[i], name) == 0) return i;
    }
    return -1;
}

int main(int argc, char **argv) {
    if (argc < 5) {
        fprintf(stderr,
            "Usage: raw_count_solver <config.json> <candidates.csv> "
            "<results.json> <best.json> [options]\n"
            "Options:\n"
            "  --max-templates N   (default %d)\n"
            "  --seed-beam N       (default %d)\n"
            "  --beam-size N       (default %d)\n"
            "  --expand-per-state N(default %d)\n"
            "  --max-nnls-iter N   (default %d)\n"
            "  --tolerance F       (default %.3f)\n"
            "  --top-k N           (default %d)\n"
            "  --threads N         (default %d)\n"
            "  --continue-after-feasible-depths N (default %d)\n",
            SCFG.max_templates, SCFG.seed_beam, SCFG.beam_size,
            SCFG.expand_per_state, SCFG.max_nnls_iter, SCFG.tolerance,
            SCFG.top_k, SCFG.threads, SCFG.continue_after_feasible_depths);
        return 1;
    }

    const char *cfg_path     = argv[1];
    const char *csv_path     = argv[2];
    const char *results_path = argv[3];
    const char *best_path    = argv[4];

    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i],"--max-templates")    && i+1<argc) { SCFG.max_templates    = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--seed-beam")   && i+1<argc) { SCFG.seed_beam        = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--beam-size")   && i+1<argc) { SCFG.beam_size        = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--expand-per-state") && i+1<argc) { SCFG.expand_per_state = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--max-nnls-iter") && i+1<argc) { SCFG.max_nnls_iter  = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--tolerance")   && i+1<argc) { SCFG.tolerance        = atof(argv[++i]); }
        else if (!strcmp(argv[i],"--top-k")       && i+1<argc) { SCFG.top_k            = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--threads")     && i+1<argc) { SCFG.threads          = atoi(argv[++i]); }
        else if (!strcmp(argv[i],"--continue-after-feasible-depths") && i+1<argc) { SCFG.continue_after_feasible_depths = atoi(argv[++i]); }
    }

    if (SCFG.beam_size  > MAX_BEAM)  SCFG.beam_size  = MAX_BEAM;
    if (SCFG.top_k      > MAX_TOP_K) SCFG.top_k      = MAX_TOP_K;

#ifdef _OPENMP
    omp_set_num_threads(SCFG.threads);
#endif

    FILE *cfg_file = fopen(cfg_path, "rb");
    if (!cfg_file) return 1;
    fseek(cfg_file, 0, SEEK_END); long cfg_sz = ftell(cfg_file); rewind(cfg_file);
    char *cfg_buf = static_cast<char*>(malloc(cfg_sz + 1));
    fread(cfg_buf, 1, cfg_sz, cfg_file); cfg_buf[cfg_sz] = 0; fclose(cfg_file);

    char *p = strstr(cfg_buf, "\"fit_total_instructions\"");
    double fit_inst = 1e9;
    if (p) {
        p = strchr(p, ':');
        if (p) { p++; fit_inst = strtod(p, NULL); }
    }

    double outer_iters = 1000.0;
    p = strstr(cfg_buf, "\"outer_iters\"");
    if (p) {
        p = strchr(p, ':');
        if (p) { p++; outer_iters = strtod(p, NULL); }
    }
    double count_scale_mpki_threshold = 0.5;
    p = strstr(cfg_buf, "\"count_scale_mpki_threshold\"");
    if (p) {
        p = strchr(p, ':');
        if (p) { p++; count_scale_mpki_threshold = strtod(p, NULL); }
    }

    if (parse_target(cfg_buf, fit_inst) < 0) { free(cfg_buf); return 1; }
    free(cfg_buf);

    double instructions_target = 1.0;
    for (int d = 0; d < g_dim; d++) {
        if (strcmp(METRIC_NAMES[g_active_idx[d]], "instructions:u") == 0) {
            instructions_target = fmax(g_target_raw[d], 1.0);
            break;
        }
    }
    for (int d = 0; d < g_dim; d++) {
        double mpki = g_target_raw[d] / instructions_target * 1000.0;
        g_metric_scale[d] = (mpki >= count_scale_mpki_threshold) ? (1.0 / 10000.0) : 1.0;
    }

    fprintf(stderr, "[raw_count_solver] dim=%d fit_inst=%.3e outer_iters=%.0f\n",
            g_dim, fit_inst, outer_iters);

    if (load_candidates_csv(csv_path, outer_iters) < 0) return 1;
    fprintf(stderr, "[raw_count_solver] loaded %d candidates\n", g_ncands);

    const char *csv_base = strrchr(csv_path, '/');
    csv_base = csv_base ? csv_base+1 : csv_path;

    seen_init();
    int seed_n = g_ncands;
    Result *seed_results = static_cast<Result*>(malloc(seed_n * sizeof(Result)));

#pragma omp parallel for schedule(dynamic, 16)
    for (int i = 0; i < seed_n; i++) {
        int idx[1] = {i};
        eval_subset(idx, 1, &seed_results[i]);
    }

    qsort(seed_results, seed_n, sizeof(Result), result_cmp);

    g_nbeam = 0; g_ntopk = 0;
    int actual_seed = (seed_n < SCFG.seed_beam) ? seed_n : SCFG.seed_beam;
    for (int i = 0; i < actual_seed; i++) {
        beam_insert(&seed_results[i], SCFG.beam_size);
        topk_insert(&seed_results[i], SCFG.top_k);
        Sig s = make_sig(seed_results[i].indices, seed_results[i].n);
        seen_insert(&s);
    }
    free(seed_results);

    int best_feasible_idx = -1;
    for (int i = 0; i < g_ntopk; i++)
        if (g_topk[i].feasible) { best_feasible_idx = i; break; }
    int feasible_depth = (best_feasible_idx >= 0) ? 1 : -1;

    fprintf(stderr, "[raw_count_solver] seed done, beam=%d topk=%d\n", g_nbeam, g_ntopk);

    ScoreIdx *scores = static_cast<ScoreIdx*>(malloc(g_ncands * sizeof(ScoreIdx)));

    for (int depth = 2; depth <= SCFG.max_templates; depth++) {
        if (feasible_depth >= 0 && depth > feasible_depth + SCFG.continue_after_feasible_depths) break;
        int max_new = g_nbeam * SCFG.expand_per_state;
        Sig  *new_sigs    = static_cast<Sig*>(malloc(max_new * sizeof(Sig)));
        int **new_idx_arr = static_cast<int**>(malloc(max_new * sizeof(int*)));
        int  *new_ns      = static_cast<int*>(malloc(max_new * sizeof(int)));
        int   n_new = 0;

        for (int b = 0; b < g_nbeam && n_new < max_new; b++) {
            int nsc = 0;
            expand_scores(&g_beam[b], scores, &nsc);
            int added = 0;
            for (int s = 0; s < nsc && added < SCFG.expand_per_state && n_new < max_new; s++) {
                int ci = scores[s].idx;
                int nn = g_beam[b].n + 1;
                if (nn > MAX_SUBSET) continue;
                int tmp[MAX_SUBSET];
                memcpy(tmp, g_beam[b].indices, g_beam[b].n * sizeof(int));
                tmp[g_beam[b].n] = ci;
                Sig sig = make_sig(tmp, nn);
                if (seen_contains(&sig)) continue;
                seen_insert(&sig);
                new_sigs[n_new] = sig;
                new_idx_arr[n_new] = static_cast<int*>(malloc(nn * sizeof(int)));
                memcpy(new_idx_arr[n_new], sig.idx, nn * sizeof(int));
                new_ns[n_new] = nn;
                n_new++; added++;
            }
        }

        if (n_new == 0) { free(new_sigs); free(new_idx_arr); free(new_ns); break; }

        Result *batch = static_cast<Result*>(malloc(n_new * sizeof(Result)));
#pragma omp parallel for schedule(dynamic, 8)
        for (int i = 0; i < n_new; i++)
            eval_subset(new_idx_arr[i], new_ns[i], &batch[i]);

        g_nbeam = 0;
        for (int i = 0; i < n_new; i++) {
            beam_insert(&batch[i], SCFG.beam_size);
            topk_insert(&batch[i], SCFG.top_k);
            if (batch[i].feasible && best_feasible_idx < 0) {
                best_feasible_idx = 0;
                feasible_depth = depth;
            }
        }

        for (int i = 0; i < n_new; i++) free(new_idx_arr[i]);
        free(batch); free(new_sigs); free(new_idx_arr); free(new_ns);

        fprintf(stderr, "[raw_count_solver] depth=%d beam=%d topk=%d feasible=%s\n",
                depth, g_nbeam, g_ntopk, best_feasible_idx >= 0 ? "yes" : "no");
    }
    free(scores);

    const Result *best = NULL;
    for (int i = 0; i < g_ntopk; i++) if (g_topk[i].feasible) { best = &g_topk[i]; break; }
    if (!best && g_ntopk > 0) best = &g_topk[0];

    JBuf jout; jbuf_init(&jout);
    jbuf_raw(&jout, "{\"config\":{");
    jbuf_raw(&jout, "\"candidate_pool_size\":"); jbuf_int(&jout, g_ncands); jbuf_raw(&jout, ",");
    jbuf_raw(&jout, "\"max_templates\":"); jbuf_int(&jout, SCFG.max_templates); jbuf_raw(&jout, ",");
    jbuf_raw(&jout, "\"tolerance\":"); jbuf_dbl(&jout, SCFG.tolerance);
    jbuf_raw(&jout, "},\"results\":[");
    for (int i = 0; i < g_ntopk; i++) {
        if (i) jbuf_raw(&jout, ",");
        emit_result_json(&jout, i+1, &g_topk[i], csv_base);
    }
    jbuf_raw(&jout, "]}");
    write_json_file(results_path, jout.buf);
    jbuf_free(&jout);

    if (best) {
        JBuf jbest; jbuf_init(&jbest);
        jbuf_raw(&jbest, "{\"config\":{");
        jbuf_raw(&jbest, "\"candidate_pool_size\":"); jbuf_int(&jbest, g_ncands); jbuf_raw(&jbest, ",");
        jbuf_raw(&jbest, "\"max_templates\":"); jbuf_int(&jbest, SCFG.max_templates); jbuf_raw(&jbest, ",");
        jbuf_raw(&jbest, "\"tolerance\":"); jbuf_dbl(&jbest, SCFG.tolerance);
        jbuf_raw(&jbest, "},\"best_result\":");
        emit_result_json(&jbest, 1, best, csv_base);
        jbuf_raw(&jbest, "}");
        write_json_file(best_path, jbest.buf);
        jbuf_free(&jbest);
    }

    fprintf(stderr, "[raw_count_solver] done. results -> %s  best -> %s\n",
            results_path, best_path);
    if (best)
        fprintf(stderr, "[raw_count_solver] best: feasible=%s max_box_viol=%.6f mean_rel_err=%.6f n=%d\n",
                best->feasible ? "yes" : "no", best->max_box_viol, best->mean_rel_err, best->n);

    free(g_seen);
    return 0;
}
