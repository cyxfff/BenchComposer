#include "raw_count_solver.hpp"

void nnls(const double *A, const double *y, int dim, int n, double *x, int max_iter) {
    if (n == 0) return;
    double *gram = static_cast<double*>(calloc(n * n, sizeof(double)));
    double *rhs  = static_cast<double*>(calloc(n,     sizeof(double)));
    for (int j = 0; j < n; j++) {
        for (int k = 0; k < n; k++) {
            double s = 0.0;
            for (int d = 0; d < dim; d++) s += A[d*n+j] * A[d*n+k];
            gram[j*n+k] = s;
        }
        double r = 0.0;
        for (int d = 0; d < dim; d++) r += A[d*n+j] * y[d];
        rhs[j] = r;
    }
    double *v = static_cast<double*>(calloc(n, sizeof(double))); v[0] = 1.0;
    for (int it = 0; it < 20; it++) {
        double *w = static_cast<double*>(calloc(n, sizeof(double)));
        for (int j = 0; j < n; j++) for (int k = 0; k < n; k++) w[j] += gram[j*n+k]*v[k];
        double norm = 0.0; for (int j = 0; j < n; j++) norm += w[j]*w[j]; norm = sqrt(norm);
        if (norm < EPS) break;
        for (int j = 0; j < n; j++) v[j] = w[j]/norm;
        free(w);
    }
    double step_denom = 0.0;
    for (int j = 0; j < n; j++) { double t=0; for(int k=0;k<n;k++) t+=gram[j*n+k]*v[k]; step_denom+=t*v[j]; }
    free(v);
    double step = (step_denom > EPS) ? 1.0/step_denom : 1.0;

    memset(x, 0, n * sizeof(double));
    double *grad = static_cast<double*>(malloc(n * sizeof(double)));
    for (int it = 0; it < max_iter; it++) {
        for (int j = 0; j < n; j++) {
            double g = -rhs[j];
            for (int k = 0; k < n; k++) g += gram[j*n+k]*x[k];
            grad[j] = g;
        }
        double max_diff = 0.0;
        for (int j = 0; j < n; j++) {
            double nx = x[j] - step * grad[j];
            if (nx < 0.0) nx = 0.0;
            double d = fabs(nx - x[j]);
            if (d > max_diff) max_diff = d;
            x[j] = nx;
        }
        double scale = 0.0; for(int j=0;j<n;j++) scale+=x[j]*x[j]; scale=sqrt(scale);
        if (max_diff <= 1e-9 * fmax(1.0, scale)) break;
    }
    free(grad); free(gram); free(rhs);
    for (int j = 0; j < n; j++) if (x[j] < 1e-10) x[j] = 0.0;
}

void eval_subset(const int *idxs, int n, Result *out) {
    memset(out, 0, sizeof(*out));
    out->n = 0;

    if (n == 0) { out->max_box_viol = 1.0; out->objective = 1e9; return; }

    double *A = static_cast<double*>(malloc(g_dim * n * sizeof(double)));
    double *y = static_cast<double*>(malloc(g_dim * sizeof(double)));
    double scales[MAX_METRICS];
    for (int d = 0; d < g_dim; d++) {
        double scaled_target = g_target_raw[d] * g_metric_scale[d];
        scales[d] = fmax(fabs(scaled_target), 1.0);
        y[d] = scaled_target / scales[d];
    }
    for (int j = 0; j < n; j++)
        for (int d = 0; d < g_dim; d++)
            A[d*n+j] = (g_cands[idxs[j]].unit_counts[d] * g_metric_scale[d]) / scales[d];

    double *coeffs = static_cast<double*>(calloc(n, sizeof(double)));
    nnls(A, y, g_dim, n, coeffs, SCFG.max_nnls_iter);
    free(A); free(y);

    int active[MAX_SUBSET]; int na = 0;
    for (int j = 0; j < n; j++) if (coeffs[j] > 0.0) active[na++] = j;

    if (na == 0) {
        free(coeffs);
        out->max_box_viol = 1.0; out->objective = 1e9; return;
    }

    double *coeffs2 = coeffs;
    double *coeffs_active = NULL;
    if (na < n) {
        double *Aa = static_cast<double*>(malloc(g_dim * na * sizeof(double)));
        double *ya = static_cast<double*>(malloc(g_dim * sizeof(double)));
        for (int d = 0; d < g_dim; d++) {
            double scaled_target = g_target_raw[d] * g_metric_scale[d];
            ya[d] = scaled_target / fmax(fabs(scaled_target), 1.0);
            for (int j = 0; j < na; j++)
                Aa[d*na+j] = (g_cands[idxs[active[j]]].unit_counts[d] * g_metric_scale[d]) / fmax(fabs(scaled_target), 1.0);
        }
        coeffs_active = static_cast<double*>(calloc(na, sizeof(double)));
        nnls(Aa, ya, g_dim, na, coeffs_active, SCFG.max_nnls_iter / 2);
        free(Aa); free(ya);
        coeffs2 = static_cast<double*>(calloc(n, sizeof(double)));
        for (int j = 0; j < na; j++) coeffs2[active[j]] = coeffs_active[j];
        free(coeffs_active);
        na = 0;
        for (int j = 0; j < n; j++) if (coeffs2[j] > 1e-10) active[na++] = j;
    }

    out->n = na;
    for (int j = 0; j < na; j++) {
        out->indices[j] = idxs[active[j]];
        out->coeffs[j]  = coeffs2[active[j]];
    }

    for (int d = 0; d < g_dim; d++) {
        double s = 0.0;
        for (int j = 0; j < na; j++)
            s += out->coeffs[j] * g_cands[out->indices[j]].unit_counts[d];
        out->raw_pred[d] = s;
    }

    for (int j = 0; j < na; j++) {
        int r = (int)round(out->coeffs[j]);
        if (out->coeffs[j] > 0.0 && r < 1) r = 1;
        out->int_repeats[j] = r;
    }
    for (int d = 0; d < g_dim; d++) {
        double s = 0.0;
        for (int j = 0; j < na; j++)
            s += out->int_repeats[j] * g_cands[out->indices[j]].unit_counts[d];
        out->int_pred[d] = s;
    }

    double tol = SCFG.tolerance;
    double sum_sq = 0.0;
    out->max_box_viol = 0.0; out->int_max_box_viol = 0.0;
    for (int d = 0; d < g_dim; d++) {
        double tv = g_target_raw[d];
        double denom = fmax(fabs(tv), 1.0);
        double rel = (out->raw_pred[d] - tv) / denom;
        out->raw_rel_err[d] = rel;
        sum_sq += rel * rel;
        double lo = (1.0 - tol) * tv, hi = (1.0 + tol) * tv;
        double under = fmax(0.0, lo - out->raw_pred[d]) / denom;
        double over  = fmax(0.0, out->raw_pred[d] - hi) / denom;
        out->raw_box_viol[d] = fmax(under, over);
        if (out->raw_box_viol[d] > out->max_box_viol) out->max_box_viol = out->raw_box_viol[d];

        double irel = (out->int_pred[d] - tv) / denom;
        out->int_rel_err[d] = irel;
        double iunder = fmax(0.0, lo - out->int_pred[d]) / denom;
        double iover  = fmax(0.0, out->int_pred[d] - hi) / denom;
        out->int_box_viol[d] = fmax(iunder, iover);
        if (out->int_box_viol[d] > out->int_max_box_viol) out->int_max_box_viol = out->int_box_viol[d];
    }
    out->mean_rel_err = sqrt(sum_sq / g_dim);
    out->feasible     = (out->max_box_viol <= EPS);
    out->int_feasible = (out->int_max_box_viol <= EPS);
    out->objective    = out->max_box_viol * 1000.0 + out->mean_rel_err;

    if (coeffs2 != coeffs) free(coeffs2);
    free(coeffs);
}

int result_cmp(const void *a, const void *b) {
    const Result *ra = (const Result *)a, *rb = (const Result *)b;
    if (ra->feasible != rb->feasible) return rb->feasible - ra->feasible;
    if (ra->max_box_viol != rb->max_box_viol)
        return (ra->max_box_viol < rb->max_box_viol) ? -1 : 1;
    if (ra->mean_rel_err != rb->mean_rel_err)
        return (ra->mean_rel_err < rb->mean_rel_err) ? -1 : 1;
    return 0;
}

static int sig_cmp(const void *a, const void *b) { return *(int*)a - *(int*)b; }

Sig make_sig(const int *idxs, int n) {
    Sig s; s.n = n;
    memcpy(s.idx, idxs, n * sizeof(int));
    qsort(s.idx, n, sizeof(int), sig_cmp);
    return s;
}

static int sig_eq(const Sig *a, const Sig *b) {
    if (a->n != b->n) return 0;
    return memcmp(a->idx, b->idx, a->n * sizeof(int)) == 0;
}

void seen_init(void) {
    if (!g_seen) g_seen = static_cast<Sig*>(calloc(SEEN_CAP, sizeof(Sig)));
    memset(g_seen, 0xff, SEEN_CAP * sizeof(Sig));
    g_seen_used = 0;
}

static uint32_t sig_hash(const Sig *s) {
    uint32_t h = 2166136261u;
    for (int i = 0; i < s->n; i++) { h ^= (uint32_t)s->idx[i]; h *= 16777619u; }
    return h;
}

int seen_contains(const Sig *s) {
    uint32_t h = sig_hash(s) & (SEEN_CAP-1);
    for (int i = 0; i < SEEN_CAP; i++) {
        uint32_t slot = (h + i) & (SEEN_CAP-1);
        if (g_seen[slot].n == -1) return 0;
        if (sig_eq(&g_seen[slot], s)) return 1;
    }
    return 0;
}

void seen_insert(const Sig *s) {
    if (g_seen_used * 2 >= SEEN_CAP) return;
    uint32_t h = sig_hash(s) & (SEEN_CAP-1);
    for (int i = 0; i < SEEN_CAP; i++) {
        uint32_t slot = (h + i) & (SEEN_CAP-1);
        if (g_seen[slot].n == -1) { g_seen[slot] = *s; g_seen_used++; return; }
        if (sig_eq(&g_seen[slot], s)) return;
    }
}

static int score_cmp_desc(const void *a, const void *b) {
    double da = ((ScoreIdx*)a)->score, db = ((ScoreIdx*)b)->score;
    return (da > db) ? -1 : (da < db) ? 1 : 0;
}

void expand_scores(const Result *res, ScoreIdx *scores, int *nscores) {
    double deficits[MAX_METRICS], overs[MAX_METRICS];
    for (int d = 0; d < g_dim; d++) {
        double tv = g_target_raw[d], denom = fmax(fabs(tv), 1.0);
        deficits[d] = fmax(0.0, tv - res->raw_pred[d]) / denom;
        overs[d]    = fmax(0.0, res->raw_pred[d] - tv) / denom;
    }
    int in_set[MAX_CANDS]; memset(in_set, 0, g_ncands * sizeof(int));
    for (int j = 0; j < res->n; j++) in_set[res->indices[j]] = 1;

    *nscores = 0;
    for (int i = 0; i < g_ncands; i++) {
        if (in_set[i]) continue;
        double gain = 0.0, penalty = 0.0;
        for (int d = 0; d < g_dim; d++) {
            double v = g_cands[i].unit_counts[d] / fmax(fabs(g_target_raw[d]), 1.0);
            gain    += deficits[d] * v;
            penalty += overs[d]    * v;
        }
        scores[(*nscores)].score = gain - 1.5 * penalty;
        scores[(*nscores)].idx   = i;
        (*nscores)++;
    }
    qsort(scores, *nscores, sizeof(ScoreIdx), score_cmp_desc);
}

void topk_insert(Result *r, int k) {
    Sig rs = make_sig(r->indices, r->n);
    for (int i = 0; i < g_ntopk; i++) {
        Sig es = make_sig(g_topk[i].indices, g_topk[i].n);
        if (sig_eq(&rs, &es)) {
            if (result_cmp(r, &g_topk[i]) < 0) g_topk[i] = *r;
            qsort(g_topk, g_ntopk, sizeof(Result), result_cmp);
            return;
        }
    }
    if (g_ntopk < k) { g_topk[g_ntopk++] = *r; }
    else if (result_cmp(r, &g_topk[g_ntopk-1]) < 0) { g_topk[g_ntopk-1] = *r; }
    qsort(g_topk, g_ntopk, sizeof(Result), result_cmp);
}

void beam_insert(Result *r, int k) {
    if (g_nbeam < k) { g_beam[g_nbeam++] = *r; }
    else if (result_cmp(r, &g_beam[g_nbeam-1]) < 0) { g_beam[g_nbeam-1] = *r; }
    qsort(g_beam, g_nbeam, sizeof(Result), result_cmp);
}
