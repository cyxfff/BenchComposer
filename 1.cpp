#include <bits/stdc++.h>
using namespace std;

using ll = long long;

ll calc(ll x, const vector<ll>& a, const vector<ll>& pre, const vector<ll>& uniq) {
    int n = a.size();
    ll right = x + n - 1;
    cout << "x " << x << "right is" << right << endl; 

    int leftCnt = lower_bound(a.begin(), a.end(), x) - a.begin();
    int rightStart = upper_bound(a.begin(), a.end(), right) - a.begin();
    int rightCnt = n - rightStart;

    int insideCnt = n - leftCnt - rightCnt;

    int ul = lower_bound(uniq.begin(), uniq.end(), x) - uniq.begin();
    int ur = upper_bound(uniq.begin(), uniq.end(), right) - uniq.begin();
    int distinctInside = ur - ul;

    ll duplicateInside = insideCnt - distinctInside;

    ll leftSum = pre[leftCnt];
    ll rightSum = pre[n] - pre[rightStart];

    ll cost = 0;
    cost += 1LL * leftCnt * (x + 1) - leftSum;
    cost += rightSum - 1LL * rightCnt * right + rightCnt;

    cost += duplicateInside;
    
    if (leftCnt > 0 && !binary_search(uniq.begin(), uniq.end(), x)) {
        cost--;
    }
    if (rightCnt > 0 && !binary_search(uniq.begin(), uniq.end(), right)) {
        cost--;
    }

    cout << "cost is " << cost << endl;
    return cost;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;

    while (T--) {
        int n;
        cin >> n;

        vector<ll> a(n);
        for (int i = 0; i < n; i++) {
            cin >> a[i];
        }

        sort(a.begin(), a.end());

        vector<ll> pre(n + 1, 0);
        for (int i = 0; i < n; i++) {
            pre[i + 1] = pre[i] + a[i];
        }

        vector<ll> uniq;
        for (int i = 0; i < n; i++) {
            if (i == 0 || a[i] != a[i - 1]) {
                uniq.push_back(a[i]);
            }
        }

        ll ans = LLONG_MAX;

        for (int i = 0; i < n; i++) {
            ll v = a[i];
            ans = min(ans, calc(v, a, pre, uniq));
            ans = min(ans, calc(v + 1, a, pre, uniq));
            ll start = v - n + 1;
            ans = min(ans, calc(start, a, pre, uniq));
            ans = min(ans, calc(start + 1, a, pre, uniq));
            cout << "ans is " << ans << endl;
        }

        cout << ans << '\n';
    }

    return 0;
}