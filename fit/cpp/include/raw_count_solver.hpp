/*
 * Shared declarations for the native raw-count sparse solver.
 */

#ifndef RAW_COUNT_SOLVER_HPP
#define RAW_COUNT_SOLVER_HPP

#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif

#include <assert.h>
#include <ctype.h>
#include <errno.h>
#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_METRICS   21
#define MAX_CANDS     32768
#define MAX_BEAM      256
#define MAX_TOP_K     200
#define MAX_SUBSET    32
#define EPS           1e-12
#define N_ALL_METRICS 22
#define SEEN_CAP (1<<20)

typedef struct {
    int max_templates;
    int seed_beam;
    int beam_size;
    int expand_per_state;
    int max_nnls_iter;
    double tolerance;
    int top_k;
    int threads;
    int continue_after_feasible_depths;
} SearchCfg;

typedef struct {
    char  module[256];
    char  case_name[512];
    char  source_csv[256];
    int   source_row;
    double unit_instructions;
    double unit_counts[MAX_METRICS];
    char  suite[128];
    char  order_tag[128];
    char  modules_field[512];
    char  params_json[1024];
} Candidate;

typedef struct {
    int    indices[MAX_SUBSET];
    int    n;
    double coeffs[MAX_SUBSET];
    int    int_repeats[MAX_SUBSET];
    double raw_pred[MAX_METRICS];
    double int_pred[MAX_METRICS];
    double raw_rel_err[MAX_METRICS];
    double int_rel_err[MAX_METRICS];
    double raw_box_viol[MAX_METRICS];
    double int_box_viol[MAX_METRICS];
    double max_box_viol;
    double int_max_box_viol;
    double mean_rel_err;
    double objective;
    int    feasible;
    int    int_feasible;
} Result;

typedef struct { char *buf; size_t len; size_t cap; } JBuf;
typedef struct { int idx[MAX_SUBSET]; int n; } Sig;
typedef struct { double score; int idx; } ScoreIdx;

extern const char *const METRIC_NAMES[MAX_METRICS];
extern const char *const ALL_METRIC_KEYS[N_ALL_METRICS];

extern SearchCfg SCFG;
extern Candidate g_cands[MAX_CANDS];
extern int g_ncands;
extern int g_dim;
extern int g_active_idx[MAX_METRICS];
extern double g_target_raw[MAX_METRICS];
extern double g_metric_scale[MAX_METRICS];
extern Sig *g_seen;
extern int g_seen_used;
extern Result g_topk[MAX_TOP_K];
extern int g_ntopk;
extern Result g_beam[MAX_BEAM];
extern int g_nbeam;

int metric_name_index(const char *name);

void jbuf_init(JBuf *j);
void jbuf_free(JBuf *j);
void jbuf_grow(JBuf *j, size_t need);
void jbuf_raw(JBuf *j, const char *s);
void jbuf_str(JBuf *j, const char *s);
void jbuf_dbl(JBuf *j, double v);
void jbuf_int(JBuf *j, int v);

int parse_target(char *json, double fit_inst);
int load_candidates_csv(const char *path, double outer_iters);
void emit_result_json(JBuf *j, int rank, const Result *r, const char *csv_basename);
void write_json_file(const char *path, const char *content);

void nnls(const double *A, const double *y, int dim, int n, double *x, int max_iter);
void eval_subset(const int *idxs, int n, Result *out);
int result_cmp(const void *a, const void *b);
Sig make_sig(const int *idxs, int n);
void seen_init(void);
int seen_contains(const Sig *s);
void seen_insert(const Sig *s);
void expand_scores(const Result *res, ScoreIdx *scores, int *nscores);
void topk_insert(Result *r, int k);
void beam_insert(Result *r, int k);

#endif
