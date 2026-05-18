#include "raw_count_solver.hpp"

void jbuf_init(JBuf *j) { j->cap=4096; j->len=0; j->buf=static_cast<char*>(malloc(j->cap)); j->buf[0]=0; }
void jbuf_free(JBuf *j) { free(j->buf); }
void jbuf_grow(JBuf *j, size_t need) {
    while (j->len + need + 1 > j->cap) { j->cap *= 2; j->buf = static_cast<char*>(realloc(j->buf, j->cap)); }
}
void jbuf_raw(JBuf *j, const char *s) {
    size_t n = strlen(s); jbuf_grow(j, n);
    memcpy(j->buf + j->len, s, n); j->len += n; j->buf[j->len] = 0;
}
void jbuf_str(JBuf *j, const char *s) {
    jbuf_raw(j, "\"");
    for (const char *p = s; *p; p++) {
        char c = *p;
        if (c == '"' || c == '\\') {
            char tmp[3] = {'\\', c, 0};
            jbuf_raw(j, tmp);
        } else {
            char tmp[2] = {c, 0};
            jbuf_raw(j, tmp);
        }
    }
    jbuf_raw(j, "\"");
}
void jbuf_dbl(JBuf *j, double v) {
    char tmp[64]; snprintf(tmp, sizeof(tmp), "%.12g", v); jbuf_raw(j, tmp);
}
void jbuf_int(JBuf *j, int v) {
    char tmp[64]; snprintf(tmp, sizeof(tmp), "%d", v); jbuf_raw(j, tmp);
}

static char *skip_ws(char *p) { while (*p && isspace((unsigned char)*p)) p++; return p; }

static char *parse_json_string(char *p, char *out, int maxlen) {
    if (*p != '"') return NULL;
    p++;
    int i = 0;
    while (*p && *p != '"') {
        if (*p == '\\') { p++; if (*p == '"' || *p == '\\') { if(i<maxlen-1) out[i++]=*p; p++; } continue; }
        if (i < maxlen-1) out[i++] = *p;
        p++;
    }
    out[i] = 0;
    if (*p == '"') p++;
    return p;
}

static char *parse_json_number(char *p, double *out) {
    char *end; *out = strtod(p, &end);
    return (end == p) ? NULL : end;
}

static char *json_find_key(char *json, const char *key) {
    char needle[256]; snprintf(needle, sizeof(needle), "\"%s\"", key);
    char *p = strstr(json, needle);
    if (!p) return NULL;
    p += strlen(needle);
    p = skip_ws(p);
    if (*p != ':') return NULL;
    p++; p = skip_ws(p);
    return p;
}

int parse_target(char *json, double fit_inst) {
    char *p = json_find_key(json, "target");
    if (!p || *p != '{') { fprintf(stderr, "no target object in config\n"); return -1; }
    p++;

    struct { const char *rate; const char *num; const char *den; } MISS_RATES[] = {
        {"br_miss_rate",      "br_mis_pred:u",      "br_retired:u"},
        {"l1i_miss_rate",     "l1i_cache_refill:u", "l1i_cache:u"},
        {"l2i_miss_rate",     "l2i_cache_refill:u", "l2i_cache:u"},
        {"l1i_tlb_miss_rate", "l1i_tlb_refill:u",   "l1i_tlb:u"},
        {"l2i_tlb_miss_rate", "l2i_tlb_refill:u",   "l2i_tlb:u"},
        {"l1d_miss_rate",     "l1d_cache_refill:u", "l1d_cache:u"},
        {"l2d_miss_rate",     "l2d_cache_refill:u", "l2d_cache:u"},
        {"l1d_tlb_miss_rate", "l1d_tlb_refill:u",   "l1d_tlb:u"},
        {"l2d_tlb_miss_rate", "l2d_tlb_refill:u",   "l2d_tlb:u"},
        {"ll_miss_rate",      "ll_cache_miss:u",    "ll_cache:u"},
    };
    int n_miss = (int)(sizeof(MISS_RATES)/sizeof(MISS_RATES[0]));

    double raw[MAX_METRICS]; int has[MAX_METRICS];
    memset(raw, 0, sizeof(raw)); memset(has, 0, sizeof(has));
    raw[0] = fit_inst; has[0] = 1;

    while (*p && *p != '}') {
        p = skip_ws(p);
        if (*p == '}') break;
        if (*p == ',') { p++; continue; }
        if (*p != '"') { p++; continue; }
        char key[128]; p = parse_json_string(p, key, sizeof(key));
        if (!p) break;
        p = skip_ws(p); if (*p == ':') p++; p = skip_ws(p);
        double val; char *np = parse_json_number(p, &val);
        if (!np) { while (*p && *p != ',' && *p != '}') p++; continue; }
        p = np;

        int raw_idx = metric_name_index(key);
        if (raw_idx >= 0 && !has[raw_idx]) {
            raw[raw_idx] = val;
            has[raw_idx] = 1;
            continue;
        }

        int klen = (int)strlen(key);
        if (klen > 5 && strcmp(key+klen-5, "_mpki") == 0) {
            char raw_key[128]; snprintf(raw_key, sizeof(raw_key), "%.*s:u", klen-5, key);
            int idx = metric_name_index(raw_key);
            if (idx > 0 && !has[idx]) { raw[idx] = val * fit_inst / 1000.0; has[idx] = 1; }
        }
        for (int r = 0; r < n_miss; r++) {
            if (strcmp(key, MISS_RATES[r].rate) == 0) {
                int ni = metric_name_index(MISS_RATES[r].num);
                int di = metric_name_index(MISS_RATES[r].den);
                if (ni >= 0 && di >= 0) {
                    if (!has[ni] && has[di]) { raw[ni] = raw[di] * val; has[ni] = 1; }
                    else if (!has[di] && has[ni] && val > EPS) { raw[di] = raw[ni] / val; has[di] = 1; }
                }
            }
        }
    }

    int changed = 1;
    while (changed) {
        changed = 0;
        for (int r = 0; r < n_miss; r++) {
            int ni = metric_name_index(MISS_RATES[r].num);
            int di = metric_name_index(MISS_RATES[r].den);
            if (ni < 0 || di < 0) continue;
            char needle[256]; snprintf(needle, sizeof(needle), "\"%s\"", MISS_RATES[r].rate);
            char *rp = strstr(json, needle);
            if (!rp) continue;
            rp += strlen(needle); rp = skip_ws(rp);
            if (*rp != ':') continue; rp++; rp = skip_ws(rp);
            double rate; if (!parse_json_number(rp, &rate)) continue;
            if (!has[ni] && has[di]) { raw[ni] = raw[di] * rate; has[ni] = 1; changed = 1; }
            else if (!has[di] && has[ni] && rate > EPS) { raw[di] = raw[ni] / rate; has[di] = 1; changed = 1; }
        }
    }

    g_dim = 0;
    for (int i = 0; i < MAX_METRICS; i++) {
        if (has[i]) {
            g_active_idx[g_dim] = i;
            g_target_raw[g_dim] = raw[i];
            g_dim++;
        }
    }
    return 0;
}

static char *read_file(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "cannot open %s: %s\n", path, strerror(errno)); return NULL; }
    fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    char *buf = static_cast<char*>(malloc(sz + 1));
    fread(buf, 1, sz, f); buf[sz] = 0; fclose(f);
    return buf;
}

static int csv_split(char *line, char **fields, int maxf) {
    int n = 0;
    char *p = line;
    while (n < maxf) {
        fields[n++] = p;
        while (*p && *p != ',') p++;
        if (!*p) break;
        *p++ = 0;
    }
    return n;
}

static int find_col(char **hdr, int nhdr, const char *name) {
    for (int i = 0; i < nhdr; i++)
        if (strcmp(hdr[i], name) == 0) return i;
    return -1;
}

int load_candidates_csv(const char *path, double outer_iters) {
    char *buf = read_file(path);
    if (!buf) return -1;

    char *line = buf;
    char *nl = strchr(line, '\n');
    if (!nl) { free(buf); return -1; }
    *nl = 0;
    if (nl > line && *(nl-1) == '\r') *(nl-1) = 0;

    char *hdr_fields[256]; int nhdr = csv_split(line, hdr_fields, 256);
    char *hdr_copy[256];
    for (int i = 0; i < nhdr; i++) hdr_copy[i] = strdup(hdr_fields[i]);

    int col_suite    = find_col(hdr_copy, nhdr, "suite");
    int col_case     = find_col(hdr_copy, nhdr, "case");
    int col_module   = find_col(hdr_copy, nhdr, "module");
    int col_order    = find_col(hdr_copy, nhdr, "order_tag");
    int col_modules  = find_col(hdr_copy, nhdr, "modules");
    int col_src_csv  = find_col(hdr_copy, nhdr, "__source_csv_name");
    int col_src_row  = find_col(hdr_copy, nhdr, "__source_row_orig");
    int col_metrics[N_ALL_METRICS];
    for (int i = 0; i < N_ALL_METRICS; i++)
        col_metrics[i] = find_col(hdr_copy, nhdr, ALL_METRIC_KEYS[i]);

    int row_idx = 0;
    line = nl + 1;
    while (*line && g_ncands < MAX_CANDS) {
        nl = strchr(line, '\n');
        if (nl) { *nl = 0; if (nl > line && *(nl-1)=='\r') *(nl-1)=0; }

        char *fields[256]; int nf = csv_split(line, fields, 256);
        if (nf >= 2) {
            int inst_col = col_metrics[1];
            double inst_raw = 0.0;
            double unit_inst = 0.0;
            if (inst_col >= 0 && inst_col < nf) {
                inst_raw = atof(fields[inst_col]);
                unit_inst = inst_raw / outer_iters;
            }

            if (inst_col >= 0 && inst_col < nf && inst_raw > 0.0 && unit_inst > EPS) {
                Candidate *c = &g_cands[g_ncands];
                memset(c, 0, sizeof(*c));

                if (col_module >= 0 && col_module < nf && fields[col_module][0])
                    snprintf(c->module, sizeof(c->module), "%s", fields[col_module]);
                else if (col_modules >= 0 && col_modules < nf && fields[col_modules][0])
                    snprintf(c->module, sizeof(c->module), "%s", fields[col_modules]);
                else if (col_case >= 0 && col_case < nf)
                    snprintf(c->module, sizeof(c->module), "%s", fields[col_case]);

                if (col_case >= 0 && col_case < nf)
                    snprintf(c->case_name, sizeof(c->case_name), "%s", fields[col_case]);
                if (col_suite >= 0 && col_suite < nf)
                    snprintf(c->suite, sizeof(c->suite), "%s", fields[col_suite]);
                if (col_order >= 0 && col_order < nf)
                    snprintf(c->order_tag, sizeof(c->order_tag), "%s", fields[col_order]);
                if (col_modules >= 0 && col_modules < nf)
                    snprintf(c->modules_field, sizeof(c->modules_field), "%s", fields[col_modules]);

                if (col_src_csv >= 0 && col_src_csv < nf && fields[col_src_csv][0])
                    snprintf(c->source_csv, sizeof(c->source_csv), "%s", fields[col_src_csv]);
                else
                    snprintf(c->source_csv, sizeof(c->source_csv), "%s", path);
                if (col_src_row >= 0 && col_src_row < nf && fields[col_src_row][0])
                    c->source_row = atoi(fields[col_src_row]);
                else
                    c->source_row = row_idx;
                c->unit_instructions = unit_inst;

                for (int d = 0; d < g_dim; d++) {
                    int mi = g_active_idx[d];
                    int col = -1;
                    for (int k = 0; k < N_ALL_METRICS; k++)
                        if (strcmp(ALL_METRIC_KEYS[k], METRIC_NAMES[mi]) == 0) { col = col_metrics[k]; break; }
                    double v = 0.0;
                    if (col >= 0 && col < nf && fields[col][0]) v = atof(fields[col]);
                    c->unit_counts[d] = v / outer_iters;
                }

                JBuf pj; jbuf_init(&pj); jbuf_raw(&pj, "{");
                int first = 1;
                for (int i = 0; i < nhdr; i++) {
                    const char *h = hdr_copy[i];
                    if (!h || !h[0] || strcmp(h," ")==0 || strcmp(h,"  ")==0) continue;
                    int skip = 0;
                    for (int k = 0; k < N_ALL_METRICS; k++) if (strcmp(h, ALL_METRIC_KEYS[k])==0) { skip=1; break; }
                    if (skip) continue;
                    if (strcmp(h,"suite")==0||strcmp(h,"case")==0||strcmp(h,"order_tag")==0||
                        strcmp(h,"modules")==0||strcmp(h,"ipc")==0) continue;
                    int hlen = (int)strlen(h);
                    if (hlen>5 && strcmp(h+hlen-5,"_mpki")==0) continue;
                    if (hlen>5 && strcmp(h+hlen-5,"_rate")==0) continue;
                    if (i >= nf || !fields[i][0]) continue;
                    if (!first) jbuf_raw(&pj, ",");
                    first = 0;
                    jbuf_str(&pj, h); jbuf_raw(&pj, ":");
                    char *end; double nv = strtod(fields[i], &end);
                    if (end != fields[i] && *end == 0) jbuf_dbl(&pj, nv);
                    else jbuf_str(&pj, fields[i]);
                }
                jbuf_raw(&pj, "}");
                snprintf(c->params_json, sizeof(c->params_json), "%s", pj.buf);
                jbuf_free(&pj);

                g_ncands++;
            }
        }
        row_idx++;
        if (!nl) break;
        line = nl + 1;
    }

    for (int i = 0; i < nhdr; i++) free(hdr_copy[i]);
    free(buf);
    return 0;
}

void emit_result_json(JBuf *j, int rank, const Result *r, const char *csv_basename) {
    jbuf_raw(j, "{");
    jbuf_raw(j, "\"rank\":"); jbuf_int(j, rank); jbuf_raw(j, ",");
    jbuf_raw(j, "\"feasible\":"); jbuf_raw(j, r->feasible ? "true" : "false"); jbuf_raw(j, ",");
    jbuf_raw(j, "\"max_box_violation\":"); jbuf_dbl(j, r->max_box_viol); jbuf_raw(j, ",");
    jbuf_raw(j, "\"mean_rel_error\":"); jbuf_dbl(j, r->mean_rel_err); jbuf_raw(j, ",");
    jbuf_raw(j, "\"objective\":"); jbuf_dbl(j, r->objective); jbuf_raw(j, ",");
    jbuf_raw(j, "\"selected_templates\":"); jbuf_int(j, r->n); jbuf_raw(j, ",");

    jbuf_raw(j, "\"coefficients\":[");
    for (int i = 0; i < r->n; i++) {
        if (i) jbuf_raw(j, ",");
        const Candidate *c = &g_cands[r->indices[i]];
        jbuf_raw(j, "{");
        jbuf_raw(j, "\"module\":"); jbuf_str(j, c->module); jbuf_raw(j, ",");
        jbuf_raw(j, "\"case\":"); jbuf_str(j, c->case_name); jbuf_raw(j, ",");
        jbuf_raw(j, "\"coefficient\":"); jbuf_dbl(j, r->coeffs[i]); jbuf_raw(j, ",");
        jbuf_raw(j, "\"repeat_count\":"); jbuf_int(j, r->int_repeats[i]); jbuf_raw(j, ",");
        jbuf_raw(j, "\"unit_instructions\":"); jbuf_dbl(j, c->unit_instructions); jbuf_raw(j, ",");
        jbuf_raw(j, "\"source_csv\":"); jbuf_str(j, csv_basename); jbuf_raw(j, ",");
        jbuf_raw(j, "\"source_row\":"); jbuf_int(j, c->source_row);
        jbuf_raw(j, "}");
    }
    jbuf_raw(j, "],");

    jbuf_raw(j, "\"raw_target\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, g_target_raw[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"raw_prediction\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, r->raw_pred[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"raw_rel_errors\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, r->raw_rel_err[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"repeat_plan_integer\":[");
    for (int i = 0; i < r->n; i++) {
        if (r->int_repeats[i] <= 0) continue;
        if (i) jbuf_raw(j, ",");
        const Candidate *c = &g_cands[r->indices[i]];
        jbuf_raw(j, "{");
        jbuf_raw(j, "\"module\":"); jbuf_str(j, c->module); jbuf_raw(j, ",");
        jbuf_raw(j, "\"case\":"); jbuf_str(j, c->case_name); jbuf_raw(j, ",");
        jbuf_raw(j, "\"repeat_count\":"); jbuf_int(j, r->int_repeats[i]); jbuf_raw(j, ",");
        jbuf_raw(j, "\"unit_instructions\":"); jbuf_dbl(j, c->unit_instructions); jbuf_raw(j, ",");
        jbuf_raw(j, "\"source_csv\":"); jbuf_str(j, csv_basename); jbuf_raw(j, ",");
        jbuf_raw(j, "\"source_row\":"); jbuf_int(j, c->source_row);
        jbuf_raw(j, "}");
    }
    jbuf_raw(j, "],");

    jbuf_raw(j, "\"integer_prediction\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, r->int_pred[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"integer_rel_errors\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, r->int_rel_err[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"integer_box_violation\":{");
    for (int d = 0; d < g_dim; d++) {
        if (d) jbuf_raw(j, ",");
        jbuf_str(j, METRIC_NAMES[g_active_idx[d]]); jbuf_raw(j, ":");
        jbuf_dbl(j, r->int_box_viol[d]);
    }
    jbuf_raw(j, "},");

    jbuf_raw(j, "\"integer_feasible\":"); jbuf_raw(j, r->int_feasible ? "true" : "false"); jbuf_raw(j, ",");
    jbuf_raw(j, "\"integer_max_box_violation\":"); jbuf_dbl(j, r->int_max_box_viol); jbuf_raw(j, ",");
    jbuf_raw(j, "\"target_metrics\":{}");
    jbuf_raw(j, "}");
}

void write_json_file(const char *path, const char *content) {
    FILE *f = fopen(path, "w");
    if (!f) { fprintf(stderr, "cannot write %s: %s\n", path, strerror(errno)); return; }
    fputs(content, f); fclose(f);
}
