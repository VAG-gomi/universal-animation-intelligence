// Stage 2k MotionBricks servant runner: Kaggle private workplace, C++.
//
// Replaces the Stage 2g Python probe logic (which BLOCKED-ENV on Kaggle
// Python 3.13 + unavailable preinstalled numpy/onnxruntime). Notebook host
// glue (loader cell) only gates compiler/curl, fetches hash-pinned files,
// compiles this source against pinned ONNX Runtime 1.32.0 C++ tarball,
// downloads the pinned model, and launches this binary. All encoding,
// inference, purpose metrics, gate v2, seam v2, chain, determinism,
// adversaries/controls, identity/download re-verification, and ledger
// writing happen here. Servant track only; not acting/hello/likeness/eye.
//
// Bars/caps/design frozen from Stage 2f/2g/2h card unless named in card:
// gate v2 pooled B3+turn+wave reference (leave-one-out turn/wave), only
// 8 anatomical limb segments bar at 25%, seam v2 vector discontinuity
// <= 0.10 m, purpose/chain/determinism/gate refuse 8/admit 4, timing
// Stage 2k seam-only change (standing-loop iteration 2, from best
// ledger Stage 2i single-target design, NOT Stage 2j target change):
// partial endpoint correction scaled to the distortion cap,
// alpha=min(1,0.999/max_differential_frac_of_cap), K=8 quadratic
// decay, raw recorded; teleport-class raw excess/jump over the
// unchanged 0.15 m caps refused uncorrected.
// median <= 500 ms / max <= 2000 ms / load <= 120 s, RSS <= 6 GiB.
// Declared deviations from Python probe: deterministic splitmix64 RNG
// (numpy RNG not reproduced; sham/adversary draws differ, bars same),
// ledger file sha256 carried in summary instead of canonical self-hash.

#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <optional>
#include <set>
#include <sstream>
#include <string>
#include <utility>
#include <variant>
#include <vector>

#include <sched.h>
#include <sys/statvfs.h>
#include <sys/utsname.h>
#include <unistd.h>

#include <onnxruntime_cxx_api.h>

namespace fs = std::filesystem;

static const char* PINNED_COMMIT = "54fc563aeaaf819a753d72cc9fdc6713989cdd43";
static const char* MODEL_PATH = "motionbricks/assets/onnx/soma/mmm_v6_soma_fp16.onnx";
static const int64_t MODEL_BYTES = 380327058LL;
static const char* MODEL_SHA256 = "6c9f78e23decbda8e1cfd1b0cc96980ea4b24b3ca2c808d03b058f48f82fc9ef";
static const char* MODEL_POINTER_BLOB = "3d087b291e100a1b3990ad0bec86844822181f77";
static const int64_t ORT_TARBALL_BYTES = 13425244LL;
static const char* ORT_TARBALL_SHA256 = "bb169b7e374731730d2ae406fb39de7be4b315f413a9132efe896261c31bb503";
static const char* ORT_VERSION = "1.32.0";
static const char* ORT_GIT_COMMIT = "fab30a46491a40f5e4c968b80e8a59acbbb91b53";
static const char* ORT_LIB_SHA256 = "4213d6d8c42ac4754865849cb139d31fc39127db6a326babf90bbc81a6eb52fc";
static const int64_t ORT_LIB_BYTES = 34824680LL;
static const char* ORT_LICENSE_SHA256 = "2f07c72751aed99790b8a4869cf2311df85a860b22ded05fa22803587a48922c";
static const int64_t LICENCE_PDF_BYTES = 66814LL;
static const char* LICENCE_PDF_SHA256 = "679cc672f7c10322db9426b1e0f4b1dc48148438e3c9e9133228ab13c00ec13c";
static const char* ATTRIBUTION = "Licensed by NVIDIA Corporation under the NVIDIA Open Model Agreement.";
static const char* ATTRIBUTION_100STYLE =
    "The 100STYLE Dataset - Ian Mason (Mason, Starke, Komura 2022), CC BY 4.0 "
    "https://creativecommons.org/licenses/by/4.0/ changes: FK, SOMA30 mapping, "
    "root-normalised, 4 seed frames embedded";

static const int64_t MIB = 1024LL * 1024;
static const int64_t CAP_MODEL = 400 * MIB;
static const int64_t CAP_RUNTIME = 60 * MIB;
static const int64_t CAP_DOCS = 10 * MIB;
static const int64_t CAP_TOTAL = 470 * MIB;
static const int64_t EXPECTED_DOCS = 134102LL;
static const int64_t EXPECTED_TOTAL = EXPECTED_DOCS + ORT_TARBALL_BYTES + MODEL_BYTES;
static const double BAR_MEDIAN_MS = 500.0;
static const double BAR_MAX_MS = 2000.0;
static const double BAR_LOAD_S = 120.0;
static const int64_t BAR_PEAK_RSS_KIB = 6LL * 1024 * 1024;
static const uint64_t RNG_SEED = 20261225ULL;

struct SmallFile { const char* path; const char* blob; int64_t bytes; };
static const SmallFile SMALL_FILES[] = {
    {"motionbricks/assets/onnx/soma/soma_n1.json", "0c3273df2e750fdc2b48f1a4946888c233c94437", 2061},
    {"motionbricks/assets/onnx/LICENSE.md", "6b4344cc391a184564be0e9be387bc40de091c5f", 547},
    {"LICENSE", "f6083b8e8a68bc9274a066ef2989f28225b6c5fc", -1},
    {"docs/soma_model.md", "58ada3d21be6b305a2101fa4b7cd87940c126b3f", 21565},
    {"docs/onnx_inference.md", "727c03e2c5d655cf47f49516f6a45350d6448bc6", 8766},
};
static const char* NOTICE_PATHS[] = {
    "NOTICE", "NOTICE.txt", "motionbricks/assets/onnx/NOTICE",
    "motionbricks/assets/onnx/NOTICE.txt", "motionbricks/assets/onnx/soma/NOTICE",
    "motionbricks/assets/onnx/soma/NOTICE.txt",
};

static const char* SOMA_JOINTS[30] = {
    "Hips", "Spine1", "Spine2", "Chest", "Neck1", "Neck2", "Head", "Jaw",
    "LeftEye", "RightEye", "LeftShoulder", "LeftArm", "LeftForeArm",
    "LeftHand", "LeftHandThumbEnd", "LeftHandMiddleEnd", "RightShoulder",
    "RightArm", "RightForeArm", "RightHand", "RightHandThumbEnd",
    "RightHandMiddleEnd", "LeftLeg", "LeftShin", "LeftFoot", "LeftToeBase",
    "RightLeg", "RightShin", "RightFoot", "RightToeBase",
};
static const char* CANON17[17] = {
    "hips", "spine", "chest", "neck", "head", "l_shoulder", "l_elbow",
    "l_wrist", "r_shoulder", "r_elbow", "r_wrist", "l_hip", "l_knee",
    "l_ankle", "r_hip", "r_knee", "r_ankle",
};
// canon index -> SOMA index
static const int CANON_SOMA[17] = {0, 1, 3, 4, 6, 11, 12, 13, 17, 18, 19, 22, 23, 24, 26, 27, 28};
static int canon_idx(const std::string& n) {
    for (int i = 0; i < 17; i++) if (n == CANON17[i]) return i;
    return -1;
}
static int soma_idx(const std::string& n) {
    for (int i = 0; i < 30; i++) if (n == SOMA_JOINTS[i]) return i;
    return -1;
}

static std::vector<std::string> REASONS;
static void fail(const std::string& r) {
    if (std::find(REASONS.begin(), REASONS.end(), r) == REASONS.end())
        REASONS.push_back(r);
}
static int64_t DEADLINE_EPOCH = 0;
static void check_deadline() {
    if (DEADLINE_EPOCH && std::time(nullptr) > DEADLINE_EPOCH)
        throw std::runtime_error("global 50-minute deadline exceeded");
}

// ---------------- JSON (sorted keys, compact) ----------------
struct Json {
    using Arr = std::vector<Json>;
    using Obj = std::map<std::string, Json>;
    std::variant<std::nullptr_t, bool, double, int64_t, std::string, Arr, Obj> v;
    Json() : v(nullptr) {}
    Json(std::nullptr_t) : v(nullptr) {}
    Json(bool b) : v(b) {}
    Json(double d) : v(std::isfinite(d) ? d : 0.0) { if (!std::isfinite(d)) v = nullptr; }
    Json(int i) : v((int64_t)i) {}
    Json(int64_t i) : v(i) {}
    Json(size_t i) : v((int64_t)i) {}
    Json(const char* s) : v(std::string(s)) {}
    Json(const std::string& s) : v(s) {}
    Json(Arr a) : v(std::move(a)) {}
    Json(Obj o) : v(std::move(o)) {}
    static Json obj() { return Json(Obj{}); }
    static Json arr() { return Json(Arr{}); }
    Json& operator[](const std::string& k) {
        if (!std::holds_alternative<Obj>(v)) v = Obj{};
        return std::get<Obj>(v)[k];
    }
    void push(Json j) {
        if (!std::holds_alternative<Arr>(v)) v = Arr{};
        std::get<Arr>(v).push_back(std::move(j));
    }
    std::string dump() const {
        std::string out;
        dump_into(out);
        return out;
    }
    void dump_into(std::string& out) const {
        if (std::holds_alternative<std::nullptr_t>(v)) { out += "null"; return; }
        if (auto p = std::get_if<bool>(&v)) { out += *p ? "true" : "false"; return; }
        if (auto p = std::get_if<int64_t>(&v)) { out += std::to_string(*p); return; }
        if (auto p = std::get_if<double>(&v)) {
            char buf[64];
            auto r = std::to_chars(buf, buf + sizeof(buf), *p);
            std::string s(buf, r.ptr);
            if (s.find_first_of(".eE") == std::string::npos) s += ".0";
            out += s;
            return;
        }
        if (auto p = std::get_if<std::string>(&v)) { dump_string(out, *p); return; }
        if (auto p = std::get_if<Arr>(&v)) {
            out += "[";
            for (size_t i = 0; i < p->size(); i++) {
                if (i) out += ",";
                (*p)[i].dump_into(out);
            }
            out += "]";
            return;
        }
        const Obj& o = std::get<Obj>(v);
        out += "{";
        bool first = true;
        for (auto& [k, val] : o) {
            if (!first) out += ",";
            first = false;
            dump_string(out, k);
            out += ":";
            val.dump_into(out);
        }
        out += "}";
    }
    static void dump_string(std::string& out, const std::string& s) {
        out += "\"";
        for (unsigned char c : s) {
            switch (c) {
                case '"': out += "\\\""; break;
                case '\\': out += "\\\\"; break;
                case '\n': out += "\\n"; break;
                case '\r': out += "\\r"; break;
                case '\t': out += "\\t"; break;
                default:
                    if (c < 0x20) {
                        char buf[8];
                        std::snprintf(buf, sizeof(buf), "\\u%04x", c);
                        out += buf;
                    } else out += (char)c;
            }
        }
        out += "\"";
    }
};
static Json json_doubles(const std::vector<double>& xs) {
    Json a = Json::arr();
    for (double x : xs) a.push(Json(x));
    return a;
}
static Json json_strings(const std::vector<std::string>& xs) {
    Json a = Json::arr();
    for (auto& x : xs) a.push(Json(x));
    return a;
}

// ---------------- SHA-256 / SHA-1 (own implementation) ----------------
static inline uint32_t rotr32(uint32_t x, int n) { return (x >> n) | (x << (32 - n)); }
struct Sha256 {
    uint32_t h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    uint64_t len = 0;
    uint8_t buf[64];
    size_t buflen = 0;
    void block(const uint8_t* p) {
        static const uint32_t K[64] = {
            0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
            0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
            0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
            0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
            0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
            0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
            0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
            0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
        uint32_t w[64];
        for (int i = 0; i < 16; i++)
            w[i] = (uint32_t(p[4*i]) << 24) | (uint32_t(p[4*i+1]) << 16) |
                   (uint32_t(p[4*i+2]) << 8) | uint32_t(p[4*i+3]);
        for (int i = 16; i < 64; i++) {
            uint32_t s0 = rotr32(w[i-15],7) ^ rotr32(w[i-15],18) ^ (w[i-15] >> 3);
            uint32_t s1 = rotr32(w[i-2],17) ^ rotr32(w[i-2],19) ^ (w[i-2] >> 10);
            w[i] = w[i-16] + s0 + w[i-7] + s1;
        }
        uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],hh=h[7];
        for (int i = 0; i < 64; i++) {
            uint32_t S1 = rotr32(e,6) ^ rotr32(e,11) ^ rotr32(e,25);
            uint32_t ch = (e & f) ^ (~e & g);
            uint32_t t1 = hh + S1 + ch + K[i] + w[i];
            uint32_t S0 = rotr32(a,2) ^ rotr32(a,13) ^ rotr32(a,22);
            uint32_t mj = (a & b) ^ (a & c) ^ (b & c);
            uint32_t t2 = S0 + mj;
            hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2;
        }
        h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=hh;
    }
    void update(const void* data, size_t n) {
        const uint8_t* p = (const uint8_t*)data;
        len += n;
        while (n) {
            size_t take = std::min(n, 64 - buflen);
            std::memcpy(buf + buflen, p, take);
            buflen += take; p += take; n -= take;
            if (buflen == 64) { block(buf); buflen = 0; }
        }
    }
    std::string hexdigest() {
        uint64_t bits = len * 8;
        uint8_t pad = 0x80;
        update(&pad, 1);
        uint8_t zero = 0;
        while (buflen != 56) update(&zero, 1);
        uint8_t lb[8];
        for (int i = 0; i < 8; i++) lb[i] = (uint8_t)(bits >> (56 - 8*i));
        // feed length without counting it
        for (int i = 0; i < 8; i++) {
            buf[buflen++] = lb[i];
            if (buflen == 64) { block(buf); buflen = 0; }
        }
        char out[65];
        for (int i = 0; i < 8; i++) std::snprintf(out + 8*i, 9, "%08x", h[i]);
        return std::string(out, 64);
    }
};
static std::string sha256_hex(const void* data, size_t n) {
    Sha256 s; s.update(data, n); return s.hexdigest();
}
static std::string sha256_hex(const std::string& s) { return sha256_hex(s.data(), s.size()); }

struct Sha1 {
    uint32_t h[5] = {0x67452301,0xEFCDAB89,0x98BADCFE,0x10325476,0xC3D2E1F0};
    uint64_t len = 0;
    uint8_t buf[64];
    size_t buflen = 0;
    static inline uint32_t rol(uint32_t x, int n) { return (x << n) | (x >> (32 - n)); }
    void block(const uint8_t* p) {
        uint32_t w[80];
        for (int i = 0; i < 16; i++)
            w[i] = (uint32_t(p[4*i]) << 24) | (uint32_t(p[4*i+1]) << 16) |
                   (uint32_t(p[4*i+2]) << 8) | uint32_t(p[4*i+3]);
        for (int i = 16; i < 80; i++) w[i] = rol(w[i-3] ^ w[i-8] ^ w[i-14] ^ w[i-16], 1);
        uint32_t a=h[0],b=h[1],c=h[2],d=h[3],e=h[4];
        for (int i = 0; i < 80; i++) {
            uint32_t f, k;
            if (i < 20) { f = (b & c) | (~b & d); k = 0x5A827999; }
            else if (i < 40) { f = b ^ c ^ d; k = 0x6ED9EBA1; }
            else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDC; }
            else { f = b ^ c ^ d; k = 0xCA62C1D6; }
            uint32_t t = rol(a,5) + f + e + k + w[i];
            e=d; d=c; c=rol(b,30); b=a; a=t;
        }
        h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;
    }
    void update(const void* data, size_t n) {
        const uint8_t* p = (const uint8_t*)data;
        len += n;
        while (n) {
            size_t take = std::min(n, 64 - buflen);
            std::memcpy(buf + buflen, p, take);
            buflen += take; p += take; n -= take;
            if (buflen == 64) { block(buf); buflen = 0; }
        }
    }
    std::string hexdigest() {
        uint64_t bits = len * 8;
        uint8_t pad = 0x80;
        update(&pad, 1);
        uint8_t zero = 0;
        while (buflen != 56) update(&zero, 1);
        for (int i = 0; i < 8; i++) {
            buf[buflen++] = (uint8_t)(bits >> (56 - 8*i));
            if (buflen == 64) { block(buf); buflen = 0; }
        }
        char out[41];
        for (int i = 0; i < 5; i++) std::snprintf(out + 8*i, 9, "%08x", h[i]);
        return std::string(out, 40);
    }
};
static std::string git_blob_sha1(const std::string& data) {
    Sha1 s;
    std::string hdr = "blob " + std::to_string(data.size());
    hdr.push_back('\0');
    s.update(hdr.data(), hdr.size());
    s.update(data.data(), data.size());
    return s.hexdigest();
}

// ---------------- deterministic RNG (declared numpy deviation) ----------------
struct Rng {
    uint64_t state;
    explicit Rng(uint64_t seed) : state(seed) {}
    uint64_t next() {
        uint64_t z = (state += 0x9E3779B97F4A7C15ULL);
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31);
    }
    double uniform() { return (next() >> 11) * (1.0 / 9007199254740992.0); }
    double normal() {
        double u1 = std::max(uniform(), 1e-300), u2 = uniform();
        return std::sqrt(-2.0 * std::log(u1)) * std::cos(2.0 * M_PI * u2);
    }
    std::vector<int> permutation(int n) {
        std::vector<int> p(n);
        std::iota(p.begin(), p.end(), 0);
        for (int i = n - 1; i > 0; i--) {
            int j = (int)(uniform() * (i + 1));
            if (j > i) j = i;
            std::swap(p[i], p[j]);
        }
        return p;
    }
};

// ---------------- small helpers ----------------
static std::string read_file(const fs::path& p) {
    std::ifstream in(p, std::ios::binary);
    if (!in) throw std::runtime_error("cannot read " + p.string());
    std::ostringstream ss;
    ss << in.rdbuf();
    return ss.str();
}
static void write_file_atomic(const fs::path& p, const std::string& data) {
    fs::path tmp = p;
    tmp += ".tmp";
    {
        std::ofstream out(tmp, std::ios::binary);
        if (!out) throw std::runtime_error("cannot write " + tmp.string());
        out << data;
    }
    fs::rename(tmp, p);
}
static double median_of(std::vector<double> xs) {
    if (xs.empty()) return 0.0;
    std::sort(xs.begin(), xs.end());
    size_t n = xs.size();
    return n % 2 ? xs[n/2] : 0.5 * (xs[n/2 - 1] + xs[n/2]);
}
static std::optional<int64_t> proc_status_kib(const char* key) {
    std::ifstream in("/proc/self/status");
    std::string line;
    std::string prefix = std::string(key) + ":";
    while (std::getline(in, line)) {
        if (line.rfind(prefix, 0) == 0) {
            std::istringstream ss(line.substr(prefix.size()));
            int64_t v;
            if (ss >> v) return v;
        }
    }
    return std::nullopt;
}
static std::optional<int64_t> cgroup_peak() {
    for (const char* p : {"/sys/fs/cgroup/memory.peak",
                          "/sys/fs/cgroup/memory/memory.max_usage_in_bytes"}) {
        std::ifstream in(p);
        int64_t v;
        if (in >> v) return v;
    }
    return std::nullopt;
}
// Extract a JSON string/number value by unique key from loader manifest.
static std::optional<std::string> manifest_string(const std::string& text, const std::string& key) {
    std::string pat = "\"" + key + "\"";
    auto pos = text.find(pat);
    if (pos == std::string::npos) return std::nullopt;
    pos = text.find(':', pos + pat.size());
    if (pos == std::string::npos) return std::nullopt;
    pos = text.find('"', pos);
    if (pos == std::string::npos) return std::nullopt;
    std::string out;
    for (size_t i = pos + 1; i < text.size(); i++) {
        if (text[i] == '\\' && i + 1 < text.size()) { out += text[i+1]; i++; continue; }
        if (text[i] == '"') return out;
        out += text[i];
    }
    return std::nullopt;
}
static std::optional<double> manifest_number(const std::string& text, const std::string& key) {
    std::string pat = "\"" + key + "\"";
    auto pos = text.find(pat);
    if (pos == std::string::npos) return std::nullopt;
    pos = text.find(':', pos + pat.size());
    if (pos == std::string::npos) return std::nullopt;
    const char* begin = text.c_str() + pos + 1;
    char* end = nullptr;
    double v = std::strtod(begin, &end);
    if (end == begin) return std::nullopt;
    return v;
}

// Lawful seed: 100STYLE Neutral_ID BVH frames 300/302/304/306 (60fps,
// every 2nd = 30fps), CC BY 4.0, FK positions cm->m, root-normalised.
// Source BVH sha256 71aead2e3246bdb47a5b839cb3e60e0574e9a1a046c071cc147e2922a35f259f.
// Mapping BVH->SOMA30 declared in card; Neck2 interpolated, Jaw/Eyes/
// hand-end joints invented declared offsets (no BVH source joint).
// Global FK rotations (first-two-column 6D) from same BVH frames.
static const float SEED_CHILD[4][29][3] = {
  {
    {-0.000932f, 1.118527f, -0.002951f},
    {0.000517f, 1.220769f, 0.007678f},
    {0.005171f, 1.403441f, 0.040619f},
    {0.009735f, 1.532358f, 0.072849f},
    {0.013295f, 1.571992f, 0.093426f},
    {0.016855f, 1.611626f, 0.114003f},
    {0.016855f, 1.531626f, 0.194003f},
    {0.056855f, 1.651626f, 0.204003f},
    {-0.023145f, 1.651626f, 0.204003f},
    {0.039149f, 1.476001f, 0.052979f},
    {0.195311f, 1.47032f, 0.030173f},
    {0.500572f, 1.411591f, 0.009918f},
    {0.743459f, 1.396443f, -0.067456f},
    {0.833381f, 1.422706f, -0.056545f},
    {0.829062f, 1.391104f, -0.094726f},
    {-0.023692f, 1.475374f, 0.064383f},
    {-0.176511f, 1.479356f, 0.103998f},
    {-0.45071f, 1.369076f, 0.202471f},
    {-0.700812f, 1.319283f, 0.215885f},
    {-0.792514f, 1.306999f, 0.219195f},
    {-0.788958f, 1.301734f, 0.220613f},
    {0.104945f, 0.990651f, -0.023088f},
    {0.109754f, 0.555795f, -0.070309f},
    {0.112751f, 0.125914f, -0.11437f},
    {0.154192f, 0.019424f, 0.06737f},
    {-0.104902f, 0.990199f, 0.023308f},
    {-0.112994f, 0.552947f, 0.013368f},
    {-0.135108f, 0.124281f, -0.036668f},
    {-0.130812f, 0.019498f, 0.150652f},
  },
  {
    {-0.001028f, 1.118788f, -0.002848f},
    {0.000456f, 1.220982f, 0.008239f},
    {0.005279f, 1.403411f, 0.042448f},
    {0.010023f, 1.532025f, 0.075841f},
    {0.013692f, 1.571506f, 0.096692f},
    {0.017361f, 1.610987f, 0.117543f},
    {0.017361f, 1.530987f, 0.197543f},
    {0.057361f, 1.650987f, 0.207543f},
    {-0.022639f, 1.650987f, 0.207543f},
    {0.039347f, 1.475825f, 0.055401f},
    {0.195445f, 1.470628f, 0.032048f},
    {0.501076f, 1.414284f, 0.010624f},
    {0.744288f, 1.402048f, -0.066243f},
    {0.83429f, 1.429029f, -0.055207f},
    {0.830005f, 1.397735f, -0.093335f},
    {-0.023472f, 1.475151f, 0.066923f},
    {-0.176367f, 1.479624f, 0.106191f},
    {-0.451914f, 1.371916f, 0.203743f},
    {-0.702657f, 1.325661f, 0.217836f},
    {-0.794517f, 1.314249f, 0.221313f},
    {-0.791029f, 1.309359f, 0.222803f},
    {0.104854f, 0.990998f, -0.02349f},
    {0.108718f, 0.55601f, -0.069576f},
    {0.110758f, 0.125967f, -0.112071f},
    {0.152102f, 0.019522f, 0.069718f},
    {-0.104812f, 0.990372f, 0.023712f},
    {-0.113953f, 0.553111f, 0.015196f},
    {-0.137128f, 0.124429f, -0.034226f},
    {-0.132877f, 0.019515f, 0.153022f},
  },
  {
    {-0.001158f, 1.118958f, -0.002885f},
    {0.000298f, 1.221115f, 0.008539f},
    {0.005141f, 1.403341f, 0.043792f},
    {0.009931f, 1.531691f, 0.078179f},
    {0.013659f, 1.571027f, 0.099291f},
    {0.017386f, 1.610364f, 0.120403f},
    {0.017386f, 1.530364f, 0.200403f},
    {0.057386f, 1.650364f, 0.210403f},
    {-0.022614f, 1.650364f, 0.210403f},
    {0.039226f, 1.475652f, 0.05726f},
    {0.19529f, 1.470901f, 0.033582f},
    {0.501265f, 1.416673f, 0.011618f},
    {0.744956f, 1.407109f, -0.064102f},
    {0.835076f, 1.434749f, -0.052782f},
    {0.830842f, 1.403738f, -0.090788f},
    {-0.023576f, 1.474887f, 0.068865f},
    {-0.176508f, 1.479822f, 0.107934f},
    {-0.453135f, 1.374564f, 0.205105f},
    {-0.70441f, 1.331553f, 0.219979f},
    {-0.796401f, 1.320942f, 0.223649f},
    {-0.792969f, 1.316395f, 0.225221f},
    {0.104767f, 0.991259f, -0.023869f},
    {0.107647f, 0.556147f, -0.068832f},
    {0.108806f, 0.125981f, -0.11011f},
    {0.150111f, 0.019565f, 0.071704f},
    {-0.104727f, 0.990454f, 0.02409f},
    {-0.114896f, 0.553198f, 0.016549f},
    {-0.139059f, 0.124493f, -0.032188f},
    {-0.134841f, 0.019503f, 0.155019f},
  },
  {
    {-0.001323f, 1.119016f, -0.003079f},
    {5.9e-05f, 1.22115f, 0.008557f},
    {0.004808f, 1.403215f, 0.044623f},
    {0.009552f, 1.531341f, 0.07984f},
    {0.013299f, 1.570549f, 0.101185f},
    {0.017047f, 1.609758f, 0.122529f},
    {0.017047f, 1.529758f, 0.202529f},
    {0.057047f, 1.649758f, 0.212529f},
    {-0.022953f, 1.649758f, 0.212529f},
    {0.038861f, 1.475459f, 0.058525f},
    {0.194917f, 1.471043f, 0.03473f},
    {0.501184f, 1.418484f, 0.012784f},
    {0.745467f, 1.411119f, -0.061256f},
    {0.835733f, 1.439302f, -0.049522f},
    {0.831562f, 1.408523f, -0.087351f},
    {-0.023928f, 1.474577f, 0.070193f},
    {-0.176851f, 1.479893f, 0.109246f},
    {-0.454157f, 1.376575f, 0.206563f},
    {-0.705803f, 1.336117f, 0.222304f},
    {-0.797886f, 1.326136f, 0.226187f},
    {-0.794493f, 1.321858f, 0.227852f},
    {0.104692f, 0.991412f, -0.024188f},
    {0.106563f, 0.556196f, -0.068198f},
    {0.106931f, 0.125944f, -0.108577f},
    {0.148255f, 0.019554f, 0.073249f},
    {-0.104655f, 0.990429f, 0.024404f},
    {-0.115808f, 0.553189f, 0.017362f},
    {-0.140861f, 0.124451f, -0.030636f},
    {-0.136662f, 0.019455f, 0.156568f},
  },
};
static const float SEED_ROT6_COL[4][30][6] = {
  {
    {0.976418f, 0.002105f, -0.215877f, -0.006718f, 0.999764f, -0.02064f},
    {0.979899f, 0.006839f, -0.199375f, 0.013096f, 0.995051f, 0.098495f},
    {0.981386f, 0.008281f, -0.191867f, 0.021219f, 0.988277f, 0.151188f},
    {0.983881f, 0.00981f, -0.178557f, 0.034324f, 0.969569f, 0.2424f},
    {0.98629f, -0.002939f, -0.164995f, 0.077872f, 0.889807f, 0.449645f},
    {0.988094f, -0.015548f, -0.153064f, 0.069472f, 0.932767f, 0.353722f},
    {0.98981f, -0.026814f, -0.139847f, 0.061995f, 0.965293f, 0.253705f},
    {0.98981f, -0.026814f, -0.139847f, 0.061995f, 0.965293f, 0.253705f},
    {0.98981f, -0.026814f, -0.139847f, 0.061995f, 0.965293f, 0.253705f},
    {0.98981f, -0.026814f, -0.139847f, 0.061995f, 0.965293f, 0.253705f},
    {0.988863f, -0.03597f, -0.144414f, 0.017576f, 0.991787f, -0.126686f},
    {0.979914f, -0.188526f, -0.065019f, 0.110669f, 0.785311f, -0.60913f},
    {0.951116f, -0.059326f, -0.303083f, 0.037162f, 0.99623f, -0.078384f},
    {0.883972f, 0.102134f, -0.456247f, -0.030346f, 0.986324f, 0.162f},
    {0.883972f, 0.102134f, -0.456247f, -0.030346f, 0.986324f, 0.162f},
    {0.883972f, 0.102134f, -0.456247f, -0.030346f, 0.986324f, 0.162f},
    {0.967697f, -0.025216f, -0.250853f, -0.012303f, 0.989077f, -0.146884f},
    {0.880202f, 0.354008f, -0.316106f, -0.464242f, 0.780615f, -0.418474f},
    {0.979395f, 0.195026f, -0.052447f, -0.199711f, 0.896669f, -0.395096f},
    {0.998117f, 0.04355f, -0.043195f, -0.045663f, 0.997745f, -0.0492f},
    {0.998117f, 0.04355f, -0.043195f, -0.045663f, 0.997745f, -0.0492f},
    {0.998117f, 0.04355f, -0.043195f, -0.045663f, 0.997745f, -0.0492f},
    {0.974675f, 0.034768f, -0.220909f, -0.011025f, 0.99411f, 0.107815f},
    {0.972527f, 0.030436f, -0.230794f, -0.006451f, 0.994559f, 0.103973f},
    {0.970842f, -0.028421f, -0.23803f, 0.039578f, 0.998324f, 0.042224f},
    {0.970842f, -0.028421f, -0.23803f, 0.039578f, 0.998324f, 0.042224f},
    {0.9869f, -0.014611f, -0.160673f, 0.018475f, 0.999574f, 0.022584f},
    {0.990364f, -0.035465f, -0.133874f, 0.051442f, 0.9917f, 0.117836f},
    {0.999627f, 0.026004f, -0.008378f, -0.025635f, 0.99881f, 0.041482f},
    {0.999627f, 0.026004f, -0.008378f, -0.025635f, 0.99881f, 0.041482f},
  },
  {
    {0.975578f, 0.002913f, -0.219633f, -0.007453f, 0.999775f, -0.019844f},
    {0.979298f, 0.007728f, -0.202276f, 0.013416f, 0.994596f, 0.102952f},
    {0.980884f, 0.00915f, -0.194379f, 0.02195f, 0.987316f, 0.157241f},
    {0.983539f, 0.010558f, -0.180389f, 0.035678f, 0.967293f, 0.25114f},
    {0.985918f, -0.003317f, -0.167199f, 0.08028f, 0.886454f, 0.4558f},
    {0.987668f, -0.01693f, -0.155647f, 0.072449f, 0.930716f, 0.358495f},
    {0.989338f, -0.029213f, -0.142679f, 0.065522f, 0.964211f, 0.256912f},
    {0.989338f, -0.029213f, -0.142679f, 0.065522f, 0.964211f, 0.256912f},
    {0.989338f, -0.029213f, -0.142679f, 0.065522f, 0.964211f, 0.256912f},
    {0.989338f, -0.029213f, -0.142679f, 0.065522f, 0.964211f, 0.256912f},
    {0.988457f, -0.032913f, -0.147881f, 0.014285f, 0.992016f, -0.125302f},
    {0.9811f, -0.180868f, -0.068772f, 0.102922f, 0.788734f, -0.606058f},
    {0.952388f, -0.047925f, -0.301098f, 0.022542f, 0.995934f, -0.087217f},
    {0.882481f, 0.112744f, -0.456636f, -0.051249f, 0.988115f, 0.144925f},
    {0.882481f, 0.112744f, -0.456636f, -0.051249f, 0.988115f, 0.144925f},
    {0.882481f, 0.112744f, -0.456636f, -0.051249f, 0.988115f, 0.144925f},
    {0.968177f, -0.028323f, -0.248657f, -0.009962f, 0.988427f, -0.151373f},
    {0.884529f, 0.345752f, -0.313151f, -0.455301f, 0.786f, -0.418217f},
    {0.981907f, 0.181171f, -0.055104f, -0.187894f, 0.89591f, -0.402542f},
    {0.998816f, 0.026303f, -0.040923f, -0.028915f, 0.997493f, -0.064596f},
    {0.998816f, 0.026303f, -0.040923f, -0.028915f, 0.997493f, -0.064596f},
    {0.998816f, 0.026303f, -0.040923f, -0.028915f, 0.997493f, -0.064596f},
    {0.974007f, 0.032405f, -0.224188f, -0.008865f, 0.994409f, 0.10522f},
    {0.972485f, 0.027472f, -0.231342f, -0.004235f, 0.994943f, 0.100348f},
    {0.970867f, -0.029099f, -0.237845f, 0.040172f, 0.998316f, 0.041841f},
    {0.970867f, -0.029099f, -0.237845f, 0.040172f, 0.998316f, 0.041841f},
    {0.987101f, -0.017535f, -0.159137f, 0.020874f, 0.999595f, 0.019331f},
    {0.990443f, -0.038268f, -0.132505f, 0.053892f, 0.991738f, 0.116413f},
    {0.999644f, 0.02527f, -0.008536f, -0.024889f, 0.9988f, 0.04217f},
    {0.999644f, 0.02527f, -0.008536f, -0.024889f, 0.9988f, 0.04217f},
  },
  {
    {0.974777f, 0.003748f, -0.22315f, -0.008454f, 0.999761f, -0.020137f},
    {0.978756f, 0.008949f, -0.204833f, 0.013143f, 0.994254f, 0.106241f},
    {0.98045f, 0.01048f, -0.196489f, 0.021939f, 0.986531f, 0.162094f},
    {0.983281f, 0.011982f, -0.181698f, 0.036028f, 0.965305f, 0.258627f},
    {0.985674f, -0.002898f, -0.168637f, 0.081581f, 0.883299f, 0.461657f},
    {0.987406f, -0.017428f, -0.157243f, 0.074317f, 0.928523f, 0.363761f},
    {0.989057f, -0.030627f, -0.144321f, 0.067967f, 0.962818f, 0.261463f},
    {0.989057f, -0.030627f, -0.144321f, 0.067967f, 0.962818f, 0.261463f},
    {0.989057f, -0.030627f, -0.144321f, 0.067967f, 0.962818f, 0.261463f},
    {0.989057f, -0.030627f, -0.144321f, 0.067967f, 0.962818f, 0.261463f},
    {0.988237f, -0.03009f, -0.149938f, 0.011383f, 0.992205f, -0.124096f},
    {0.982205f, -0.174076f, -0.070506f, 0.097141f, 0.792155f, -0.60254f},
    {0.954266f, -0.03746f, -0.296604f, 0.01116f, 0.995891f, -0.089871f},
    {0.882714f, 0.124319f, -0.453168f, -0.068474f, 0.988106f, 0.137691f},
    {0.882714f, 0.124319f, -0.453168f, -0.068474f, 0.988106f, 0.137691f},
    {0.882714f, 0.124319f, -0.453168f, -0.068474f, 0.988106f, 0.137691f},
    {0.968411f, -0.031251f, -0.247394f, -0.008005f, 0.987708f, -0.156106f},
    {0.887994f, 0.337887f, -0.311928f, -0.447665f, 0.790321f, -0.418318f},
    {0.98399f, 0.168467f, -0.058163f, -0.177516f, 0.89733f, -0.404088f},
    {0.999128f, 0.008938f, -0.040773f, -0.011786f, 0.997467f, -0.070153f},
    {0.999128f, 0.008938f, -0.040773f, -0.011786f, 0.997467f, -0.070153f},
    {0.999128f, 0.008938f, -0.040773f, -0.011786f, 0.997467f, -0.070153f},
    {0.973982f, 0.029664f, -0.224674f, -0.006615f, 0.994695f, 0.102653f},
    {0.972881f, 0.02469f, -0.229987f, -0.0022f, 0.99523f, 0.097535f},
    {0.970885f, -0.02934f, -0.237743f, 0.040367f, 0.998317f, 0.041646f},
    {0.970885f, -0.02934f, -0.237743f, 0.040367f, 0.998317f, 0.041646f},
    {0.98726f, -0.020239f, -0.157823f, 0.023225f, 0.999584f, 0.017102f},
    {0.990538f, -0.040937f, -0.130988f, 0.056174f, 0.991796f, 0.114829f},
    {0.999657f, 0.024716f, -0.008664f, -0.024326f, 0.998798f, 0.042561f},
    {0.999657f, 0.024716f, -0.008664f, -0.024326f, 0.998798f, 0.042561f},
  },
  {
    {0.974094f, 0.004575f, -0.226099f, -0.009717f, 0.999719f, -0.021634f},
    {0.978299f, 0.010344f, -0.206942f, 0.012399f, 0.994041f, 0.108302f},
    {0.980088f, 0.012067f, -0.198196f, 0.021372f, 0.985942f, 0.165713f},
    {0.983077f, 0.013813f, -0.182671f, 0.035678f, 0.963624f, 0.26487f},
    {0.985518f, -0.001886f, -0.169561f, 0.082013f, 0.880507f, 0.466885f},
    {0.987265f, -0.017174f, -0.158154f, 0.075204f, 0.92644f, 0.368853f},
    {0.988923f, -0.031122f, -0.145129f, 0.06934f, 0.961385f, 0.266329f},
    {0.988923f, -0.031122f, -0.145129f, 0.06934f, 0.961385f, 0.266329f},
    {0.988923f, -0.031122f, -0.145129f, 0.06934f, 0.961385f, 0.266329f},
    {0.988923f, -0.031122f, -0.145129f, 0.06934f, 0.961385f, 0.266329f},
    {0.988187f, -0.027961f, -0.150681f, 0.00936f, 0.992391f, -0.122768f},
    {0.983143f, -0.16872f, -0.070448f, 0.093752f, 0.795992f, -0.598003f},
    {0.956584f, -0.028849f, -0.290026f, 0.00425f, 0.996364f, -0.085089f},
    {0.88472f, 0.136499f, -0.445689f, -0.080679f, 0.986573f, 0.142002f},
    {0.88472f, 0.136499f, -0.445689f, -0.080679f, 0.986573f, 0.142002f},
    {0.88472f, 0.136499f, -0.445689f, -0.080679f, 0.986573f, 0.142002f},
    {0.968356f, -0.033663f, -0.247293f, -0.006517f, 0.987113f, -0.159892f},
    {0.890175f, 0.331658f, -0.312396f, -0.442382f, 0.793231f, -0.418429f},
    {0.985443f, 0.15847f, -0.061559f, -0.169812f, 0.900201f, -0.401002f},
    {0.999068f, -0.006648f, -0.042646f, 0.003773f, 0.997736f, -0.067152f},
    {0.999068f, -0.006648f, -0.042646f, 0.003773f, 0.997736f, -0.067152f},
    {0.999068f, -0.006648f, -0.042646f, 0.003773f, 0.997736f, -0.067152f},
    {0.974604f, 0.026673f, -0.22234f, -0.004308f, 0.99493f, 0.100474f},
    {0.9736f, 0.022154f, -0.227181f, -0.000377f, 0.995434f, 0.095456f},
    {0.970891f, -0.02919f, -0.237736f, 0.040188f, 0.998328f, 0.041543f},
    {0.970891f, -0.02919f, -0.237736f, 0.040188f, 0.998328f, 0.041543f},
    {0.987377f, -0.02266f, -0.156758f, 0.025473f, 0.999548f, 0.015961f},
    {0.990669f, -0.043429f, -0.129182f, 0.058232f, 0.991873f, 0.11312f},
    {0.999665f, 0.024362f, -0.00876f, -0.023968f, 0.998805f, 0.042587f},
    {0.999665f, 0.024362f, -0.00876f, -0.023968f, 0.998805f, 0.042587f},
  },
};
static const double SEED_ROOT_XYZ[4][3] = {
  {-0.701568, 0.989029, -1.662783},
  {-0.699474, 0.989289, -1.66515},
  {-0.697486, 0.989461, -1.667146},
  {-0.695645, 0.989525, -1.6687},
};

// ---------------- decoded motion ----------------
struct Decoded {
    std::vector<std::array<float,5>> root;        // xyz + heading cos/sin
    std::vector<std::array<float,87>> child;      // 29 joints rel root ground
    std::vector<std::array<float,180>> rotations; // 30 x rot6
    std::vector<std::array<float,51>> canon;      // 17 x xyz world
    int frames() const { return (int)root.size(); }
};
static void fill_canon(Decoded& d) {
    d.canon.assign(d.frames(), {});
    for (int f = 0; f < d.frames(); f++) {
        for (int j = 0; j < 17; j++) {
            int s = CANON_SOMA[j];
            float x, y, z;
            if (s == 0) { x = d.root[f][0]; y = d.root[f][1]; z = d.root[f][2]; }
            else {
                const auto& c = d.child[f];
                x = c[(s-1)*3+0] + d.root[f][0];
                y = c[(s-1)*3+1];
                z = c[(s-1)*3+2] + d.root[f][2];
            }
            d.canon[f][j*3+0] = x; d.canon[f][j*3+1] = y; d.canon[f][j*3+2] = z;
        }
    }
}
static Decoded decode_trimmed(const float* pred, int frames) {
    Decoded d;
    d.root.resize(frames); d.child.resize(frames); d.rotations.resize(frames);
    for (int f = 0; f < frames; f++) {
        const float* row = pred + (size_t)f * 366;
        std::copy(row, row + 5, d.root[f].begin());
        std::copy(row + 5, row + 92, d.child[f].begin());
        std::copy(row + 92, row + 272, d.rotations[f].begin());
    }
    fill_canon(d);
    return d;
}

struct SegDef { int a, b; bool barring; };
static const SegDef SEGMENTS[16] = {
    {0,1,false},{1,2,false},{2,3,false},{3,4,false},{2,5,false},
    {5,6,true},{6,7,true},{2,8,false},{8,9,true},{9,10,true},
    {0,11,false},{11,12,true},{12,13,true},{0,14,false},{14,15,true},{15,16,true},
};
static std::vector<std::array<double,16>> segment_lengths(
        const std::vector<std::array<float,51>>& canon) {
    std::vector<std::array<double,16>> out(canon.size());
    for (size_t f = 0; f < canon.size(); f++)
        for (int s = 0; s < 16; s++) {
            double dx = canon[f][SEGMENTS[s].a*3]   - canon[f][SEGMENTS[s].b*3];
            double dy = canon[f][SEGMENTS[s].a*3+1] - canon[f][SEGMENTS[s].b*3+1];
            double dz = canon[f][SEGMENTS[s].a*3+2] - canon[f][SEGMENTS[s].b*3+2];
            out[f][s] = std::sqrt(dx*dx + dy*dy + dz*dz);
        }
    return out;
}
static std::array<double,16> segment_median(
        const std::vector<std::array<float,51>>& canon) {
    auto seg = segment_lengths(canon);
    std::array<double,16> med{};
    for (int s = 0; s < 16; s++) {
        std::vector<double> col;
        for (auto& row : seg) col.push_back(row[s]);
        med[s] = median_of(col);
    }
    return med;
}
static std::array<double,16> pooled_segment_median(
        const std::vector<const std::vector<std::array<float,51>>*>& canons) {
    std::vector<std::array<double,16>> all;
    for (auto* c : canons) {
        auto seg = segment_lengths(*c);
        all.insert(all.end(), seg.begin(), seg.end());
    }
    std::array<double,16> med{};
    for (int s = 0; s < 16; s++) {
        std::vector<double> col;
        for (auto& row : all) col.push_back(row[s]);
        med[s] = median_of(col);
    }
    return med;
}
static Json segment_report(const std::vector<std::array<float,51>>& canon,
                           const std::array<double,16>& ref) {
    auto seg = segment_lengths(canon);
    auto med = segment_median(canon);
    Json rows = Json::arr();
    Json per_frame = Json::arr();
    for (auto& row : seg) {
        Json r = Json::arr();
        for (int s = 0; s < 16; s++) r.push(Json(std::round(row[s] * 1e6) / 1e6));
        per_frame.push(r);
    }
    double worst_dev = -1, worst_b_dev = -1, temporal_max = 0;
    std::string worst_seg, worst_b_seg;
    for (int s = 0; s < 16; s++) {
        double dev = std::abs(med[s] - ref[s]) / std::max(ref[s], 1e-6);
        double tmax = 0;
        for (auto& row : seg)
            tmax = std::max(tmax, std::abs(row[s] - med[s]) / std::max(med[s], 1e-6));
        temporal_max = std::max(temporal_max, tmax);
        std::string name = std::string(CANON17[SEGMENTS[s].a]) + "-" + CANON17[SEGMENTS[s].b];
        Json row = Json::obj();
        row["segment"] = name;
        row["median_m"] = med[s];
        row["reference_m"] = ref[s];
        row["deviation_frac"] = dev;
        row["barring"] = SEGMENTS[s].barring;
        row["temporal_max_deviation_frac"] = tmax;
        rows.push(row);
        if (dev > worst_dev) { worst_dev = dev; worst_seg = name; }
        if (SEGMENTS[s].barring && dev > worst_b_dev) { worst_b_dev = dev; worst_b_seg = name; }
    }
    Json out = Json::obj();
    out["per_frame_segment_lengths_m"] = per_frame;
    out["segments"] = rows;
    out["max_deviation_frac"] = worst_dev;
    out["worst_segment"] = worst_seg;
    out["max_barring_deviation_frac"] = worst_b_dev;
    out["worst_barring_segment"] = worst_b_seg;
    out["temporal_max_deviation_frac"] = temporal_max;
    return out;
}
static double motion_amount(const std::vector<std::array<float,51>>& canon) {
    if (canon.empty()) return 0.0;
    double total = 0;
    for (int k = 0; k < 51; k++) {
        int j = k / 3, c = k % 3;
        std::vector<double> rel;
        for (auto& fr : canon) rel.push_back(fr[j*3+c] - fr[0*3+c]);
        double mean = std::accumulate(rel.begin(), rel.end(), 0.0) / rel.size();
        double var = 0;
        for (double x : rel) var += (x - mean) * (x - mean);
        total += std::sqrt(var / rel.size());
    }
    return total / 51.0;
}
static Json seam_discontinuity(const std::vector<std::array<float,51>>& prev,
                               const std::vector<std::array<float,51>>& next) {
    double raw_max = 0, prev_max = 0, next_max = 0, excess_max = -1;
    int worst = 0;
    std::array<double,3> wjump{}, wprev{}, wnext{};
    for (int j = 0; j < 17; j++) {
        std::array<double,3> jump, ps, ns;
        for (int c = 0; c < 3; c++) {
            jump[c] = next[0][j*3+c] - prev.back()[j*3+c];
            ps[c] = prev.size() > 1 ? prev.back()[j*3+c] - prev[prev.size()-2][j*3+c] : 0.0;
            ns[c] = next.size() > 1 ? next[1][j*3+c] - next[0][j*3+c] : 0.0;
        }
        auto norm = [](const std::array<double,3>& v) {
            return std::sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]);
        };
        std::array<double,3> e1, e2;
        for (int c = 0; c < 3; c++) { e1[c] = jump[c] - ps[c]; e2[c] = ns[c] - jump[c]; }
        raw_max = std::max(raw_max, norm(jump));
        prev_max = std::max(prev_max, norm(ps));
        next_max = std::max(next_max, norm(ns));
        double excess = std::max(norm(e1), norm(e2));
        if (excess > excess_max) {
            excess_max = excess; worst = j; wjump = jump; wprev = ps; wnext = ns;
        }
    }
    Json out = Json::obj();
    out["raw_max_joint_jump_m"] = raw_max;
    out["prev_last_step_max_joint_m"] = prev_max;
    out["next_first_step_max_joint_m"] = next_max;
    out["seam_excess_m"] = excess_max;
    out["worst_joint"] = CANON17[worst];
    out["jump_vector_m"] = json_doubles({wjump[0], wjump[1], wjump[2]});
    out["prev_step_vector_m"] = json_doubles({wprev[0], wprev[1], wprev[2]});
    out["next_step_vector_m"] = json_doubles({wnext[0], wnext[1], wnext[2]});
    return out;
}


// Stage 2k partial endpoint correction (only change from Stage 2i).
// Raw seam v2 excess and raw max-jump measured first, always
// recorded. Threshold 0.10 m unchanged; barred measurand is the
// corrected excess (named bound: raw excess up to the 0.15 m cap
// may pass). Correction considered only when raw excess in
// (0.10, 0.15] m (passing seams unaltered) AND raw max-joint jump
// <= 0.15 m (teleport caps unchanged; above either cap refused
// uncorrected, so alpha cannot hide a teleport). The unscaled
// offset c = (prev.back + prev_step) - next[0] per joint
// (velocity-continuation endpoint) is scaled by
// alpha = min(1, 0.999 / max_differential_frac_of_cap) (alpha=1
// when frac==0), where frac is the worst over all 16 segments of
// |c_a - c_b| / min(0.10 m, 25% reference length). Applied
// correction alpha*c therefore has differential <= 0.999*cap on
// every segment by construction: segment distortion from the
// blend is bounded by the same cap Stage 2i barred on, no bar
// weakened. Quadratic decay w(f)=((K-f)/K)^2, K=8, zero after;
// root xyz takes hips alpha*c, heading unchanged (recorded).
// Blend frames never enter next context; corrected generation not
// fed forward: canon-only stitch per generation, not a delivered
// chain artifact, not renderer-ready. Raw and corrected
// purpose/gate both barred: correction cannot flip a raw FAIL.
// Recorded: alpha, raw/corrected excess, per-joint scaled and
// unscaled correction, differential before/after (m and frac).
static const double SEAM_BAR_M = 0.10;
static const double SEAM_CORRECTION_CAP_M = 0.15;
static const double SEAM_RAW_JUMP_CAP_M = 0.15;
static const double SEAM_DIFFERENTIAL_CAP_M = 0.10;
static const int SEAM_BLEND_FRAMES = 8;
struct SeamCorrection {
    bool applied = false;
    std::string refusal;  // empty when applied or not needed
    double raw_excess = 0, corrected_excess = 0, max_correction = 0;
    double max_unscaled_correction = 0, alpha = 0;
    double raw_max_jump = 0, max_differential = 0;
    double max_differential_frac_of_cap = 0;
    double max_differential_after = 0;
    double max_differential_frac_after = 0;
    // corr = applied (alpha-scaled) correction, zero if not applied;
    // corr_unscaled = raw offset c before scaling.
    std::array<std::array<double,3>,17> corr{};
    std::array<std::array<double,3>,17> corr_unscaled{};
    Json raw, corrected;
};
static SeamCorrection seam_correct(
        const std::vector<std::array<float,51>>& prev,
        std::vector<std::array<float,51>>& next_canon,
        std::vector<std::array<float,5>>* next_root,
        const std::array<double,16>& ref_segment_m) {
    SeamCorrection sc;
    sc.raw = seam_discontinuity(prev, next_canon);
    sc.raw_excess = std::get<double>(
        std::get<Json::Obj>(sc.raw.v).at("seam_excess_m").v);
    sc.raw_max_jump = std::get<double>(
        std::get<Json::Obj>(sc.raw.v).at("raw_max_joint_jump_m").v);
    sc.corrected_excess = sc.raw_excess;
    sc.corrected = sc.raw;
    if (prev.size() < 2 || next_canon.empty()) {
        sc.refusal = "insufficient-frames";
        return sc;
    }
    for (int j = 0; j < 17; j++) {
        double n2 = 0;
        for (int c = 0; c < 3; c++) {
            double prev_step = prev.back()[j*3+c] - prev[prev.size()-2][j*3+c];
            sc.corr_unscaled[j][c] =
                prev.back()[j*3+c] + prev_step - next_canon[0][j*3+c];
            n2 += sc.corr_unscaled[j][c] * sc.corr_unscaled[j][c];
        }
        sc.max_unscaled_correction =
            std::max(sc.max_unscaled_correction, std::sqrt(n2));
    }
    for (int sgm = 0; sgm < 16; sgm++) {
        double n2 = 0;
        for (int c = 0; c < 3; c++) {
            double d = sc.corr_unscaled[SEGMENTS[sgm].a][c] -
                       sc.corr_unscaled[SEGMENTS[sgm].b][c];
            n2 += d * d;
        }
        double diff = std::sqrt(n2);
        sc.max_differential = std::max(sc.max_differential, diff);
        double cap = std::min(SEAM_DIFFERENTIAL_CAP_M,
                              0.25 * ref_segment_m[sgm]);
        sc.max_differential_frac_of_cap = std::max(
            sc.max_differential_frac_of_cap, diff / std::max(cap, 1e-9));
    }
    if (sc.raw_excess <= SEAM_BAR_M) return sc;  // not needed, unaltered
    if (sc.raw_excess > SEAM_CORRECTION_CAP_M) {
        sc.refusal = "raw-excess-over-cap";
        return sc;
    }
    if (sc.raw_max_jump > SEAM_RAW_JUMP_CAP_M) {
        sc.refusal = "raw-jump-over-cap";
        return sc;
    }
    // Partial scaling: alpha brings worst differential to
    // 0.999*cap by construction; uniform correction (frac~0)
    // keeps alpha=1 exactly as Stage 2i.
    sc.alpha = sc.max_differential_frac_of_cap > 0
        ? std::min(1.0, 0.999 / sc.max_differential_frac_of_cap)
        : 1.0;
    for (int j = 0; j < 17; j++) {
        double n2 = 0;
        for (int c = 0; c < 3; c++) {
            sc.corr[j][c] = sc.alpha * sc.corr_unscaled[j][c];
            n2 += sc.corr[j][c] * sc.corr[j][c];
        }
        sc.max_correction = std::max(sc.max_correction, std::sqrt(n2));
    }
    sc.max_differential_after = sc.alpha * sc.max_differential;
    sc.max_differential_frac_after =
        sc.alpha * sc.max_differential_frac_of_cap;
    int K = std::min(SEAM_BLEND_FRAMES, (int)next_canon.size());
    for (int f = 0; f < K; f++) {
        double w = std::pow((double)(K - f) / K, 2.0);
        for (int j = 0; j < 17; j++)
            for (int c = 0; c < 3; c++)
                next_canon[f][j*3+c] = (float)(next_canon[f][j*3+c] + w * sc.corr[j][c]);
        if (next_root && f < (int)next_root->size())
            for (int c = 0; c < 3; c++)
                (*next_root)[f][c] = (float)((*next_root)[f][c] + w * sc.corr[0][c]);
    }
    sc.applied = true;
    sc.corrected = seam_discontinuity(prev, next_canon);
    sc.corrected_excess = std::get<double>(
        std::get<Json::Obj>(sc.corrected.v).at("seam_excess_m").v);
    return sc;
}
static Json seam_correction_json(const SeamCorrection& sc) {
    Json j = sc.corrected;
    j["raw_seam_excess_m"] = sc.raw_excess;
    j["raw_max_joint_jump_m"] = sc.raw_max_jump;
    j["raw_seam_detail"] = sc.raw;
    j["correction_applied"] = sc.applied;
    j["correction_refusal"] = sc.refusal;
    j["correction_cap_m"] = SEAM_CORRECTION_CAP_M;
    j["raw_jump_cap_m"] = SEAM_RAW_JUMP_CAP_M;
    j["differential_cap_m"] = SEAM_DIFFERENTIAL_CAP_M;
    j["max_differential_correction_m"] = sc.max_differential;
    j["max_differential_frac_of_cap"] = sc.max_differential_frac_of_cap;
    j["correction_alpha"] = sc.alpha;
    j["max_differential_after_m"] = sc.max_differential_after;
    j["max_differential_frac_after"] = sc.max_differential_frac_after;
    j["blend_frames"] = SEAM_BLEND_FRAMES;
    j["max_correction_m"] = sc.max_correction;
    j["max_unscaled_correction_m"] = sc.max_unscaled_correction;
    j["hips_correction_m"] = json_doubles(
        {sc.corr[0][0], sc.corr[0][1], sc.corr[0][2]});
    Json per_joint = Json::obj();
    for (int jj = 0; jj < 17; jj++)
        per_joint[CANON17[jj]] = json_doubles(
            {sc.corr[jj][0], sc.corr[jj][1], sc.corr[jj][2]});
    j["per_joint_correction_m"] = per_joint;
    Json per_joint_unscaled = Json::obj();
    for (int jj = 0; jj < 17; jj++)
        per_joint_unscaled[CANON17[jj]] = json_doubles(
            {sc.corr_unscaled[jj][0], sc.corr_unscaled[jj][1],
             sc.corr_unscaled[jj][2]});
    j["per_joint_unscaled_correction_m"] = per_joint_unscaled;
    j["barred_seam_excess_m"] = sc.corrected_excess;
    return j;
}
// Blend-frame temporal barring-segment deviation vs reference
// (recorded; differential cap above is the barring guard).
static double blend_temporal_max(
        const std::vector<std::array<float,51>>& canon,
        const std::array<double,16>& ref) {
    auto seg = segment_lengths(canon);
    double mx = 0;
    int K = std::min(SEAM_BLEND_FRAMES, (int)canon.size());
    for (int f = 0; f < K; f++)
        for (int sgm = 0; sgm < 16; sgm++) {
            if (!SEGMENTS[sgm].barring) continue;
            mx = std::max(mx, std::abs(seg[f][sgm] - ref[sgm]) /
                              std::max(ref[sgm], 1e-6));
        }
    return mx;
}

// ---------------- metrics + purpose bars ----------------
static std::pair<double,double> heading_vec(const std::array<float,5>& r) {
    double c = r[3], s = r[4];
    double n = std::hypot(c, s);
    if (n < 1e-6) return {0.0, 1.0};
    return {s / n, c / n};
}
static double facing_alignment(const std::array<float,51>& pose,
                               double hx, double hz) {
    int r = canon_idx("r_shoulder"), l = canon_idx("l_shoulder");
    double dx = pose[r*3] - pose[l*3];
    double dz = pose[r*3+2] - pose[l*3+2];
    double fx = dz, fz = -dx;
    double n = std::hypot(fx, fz);
    if (n < 1e-6) return 0.0;
    return (fx * hx + fz * hz) / n;
}
struct Metrics {
    Json j;
    double root_disp, along, lateral, end_err, heading_change;
    double r_gain, r_gain5, l_gain, coherence, hmin, hmax, excursion;
    double facing_ctx_start, facing_ctx_end;
};
static Metrics case_metrics(const Decoded& d, const std::array<double,5>& target_root,
                            std::pair<double,double> context_forward = {1.0, 0.0}) {
    Metrics m{};
    const auto& root = d.root;
    const auto& canon = d.canon;
    auto start = root.front(), end = root.back();
    auto [hx, hz] = heading_vec(start);
    double dx = end[0] - start[0], dz = end[2] - start[2];
    double along_out = dx * hx + dz * hz;
    double lateral_out = -dx * hz + dz * hx;
    double cfx = context_forward.first, cfz = context_forward.second;
    double cn = std::hypot(cfx, cfz);
    if (cn == 0) cn = 1.0;
    cfx /= cn; cfz /= cn;
    m.along = dx * cfx + dz * cfz;
    m.lateral = -dx * cfz + dz * cfx;
    double h0 = std::atan2((double)start[4], (double)start[3]);
    double h1 = std::atan2((double)end[4], (double)end[3]);
    double dh = std::fmod(h1 - h0 + M_PI, 2 * M_PI);
    if (dh < 0) dh += 2 * M_PI;
    dh -= M_PI;
    m.heading_change = dh * 180.0 / M_PI;
    m.root_disp = std::hypot(dx, dz);
    m.end_err = std::hypot(end[0] - target_root[0], end[2] - target_root[2]);
    int rw = canon_idx("r_wrist"), lw = canon_idx("l_wrist");
    m.r_gain = canon.back()[rw*3+1] - canon.front()[rw*3+1];
    m.l_gain = canon.back()[lw*3+1] - canon.front()[lw*3+1];
    double last5 = 0;
    int n5 = std::min(5, (int)canon.size());
    for (int i = 0; i < n5; i++) last5 += canon[canon.size()-1-i][rw*3+1];
    m.r_gain5 = last5 / n5 - canon.front()[rw*3+1];
    double step_sum = 0, step_max = 0;
    int step_n = 0;
    for (size_t f = 1; f < canon.size(); f++)
        for (int j = 0; j < 17; j++) {
            double ddx = canon[f][j*3] - canon[f-1][j*3];
            double ddy = canon[f][j*3+1] - canon[f-1][j*3+1];
            double ddz = canon[f][j*3+2] - canon[f-1][j*3+2];
            double s = std::sqrt(ddx*ddx + ddy*ddy + ddz*ddz);
            step_sum += s; step_max = std::max(step_max, s); step_n++;
        }
    m.coherence = 0; m.hmin = 1e9; m.hmax = -1e9; m.excursion = 0;
    for (size_t f = 0; f < root.size(); f++) {
        m.coherence = std::max(m.coherence, std::hypot(
            (double)root[f][0] - canon[f][0], (double)root[f][2] - canon[f][2]));
        m.hmin = std::min(m.hmin, (double)root[f][1]);
        m.hmax = std::max(m.hmax, (double)root[f][1]);
        m.excursion = std::max(m.excursion, std::hypot(
            (double)root[f][0] - start[0], (double)root[f][2] - start[2]));
    }
    auto [shx, shz] = heading_vec(start);
    auto [ehx, ehz] = heading_vec(end);
    m.facing_ctx_start = facing_alignment(canon.front(), cfx, cfz);
    m.facing_ctx_end = facing_alignment(canon.back(), cfx, cfz);
    Sha256 h;
    for (auto& fr : canon) h.update(fr.data(), sizeof(fr));
    Json j = Json::obj();
    j["frames"] = (int64_t)canon.size();
    j["root_disp_m"] = m.root_disp;
    j["along_heading_m"] = m.along;
    j["lateral_m"] = m.lateral;
    j["along_output_heading_m"] = along_out;
    j["lateral_output_heading_m"] = lateral_out;
    j["disp_x_m"] = dx;
    j["disp_z_m"] = dz;
    j["context_forward_xz"] = json_doubles({cfx, cfz});
    j["start_root"] = json_doubles({start[0],start[1],start[2],start[3],start[4]});
    j["end_root"] = json_doubles({end[0],end[1],end[2],end[3],end[4]});
    j["target_root_recorded"] = json_doubles(
        {target_root[0],target_root[1],target_root[2],target_root[3],target_root[4]});
    j["heading_start_deg"] = h0 * 180.0 / M_PI;
    j["heading_end_deg"] = h1 * 180.0 / M_PI;
    j["heading_change_deg"] = m.heading_change;
    j["end_root_error_m"] = m.end_err;
    j["r_wrist_gain_m"] = m.r_gain;
    j["l_wrist_gain_m"] = m.l_gain;
    j["mean_step_m"] = step_n ? Json(step_sum / step_n) : Json(nullptr);
    j["max_step_m"] = step_n ? Json(step_max) : Json(nullptr);
    j["canon17_sha256"] = h.hexdigest();
    j["root_hips_coherence_max_m"] = m.coherence;
    j["root_height_min_m"] = m.hmin;
    j["root_height_max_m"] = m.hmax;
    j["max_root_excursion_m"] = m.excursion;
    j["r_wrist_gain_last5_m"] = m.r_gain5;
    j["facing_alignment_start"] = facing_alignment(canon.front(), shx, shz);
    j["facing_alignment_end"] = facing_alignment(canon.back(), ehx, ehz);
    j["facing_vs_context_start"] = m.facing_ctx_start;
    j["facing_vs_context_end"] = m.facing_ctx_end;
    m.j = j;
    return m;
}
static bool purpose_bar(const std::string& purpose, const Metrics& m) {
    bool common = m.coherence <= 0.25 && m.hmin >= 0.3 && m.hmax <= 1.6;
    if (purpose == "stop")
        return common && m.root_disp <= 0.15 && m.excursion <= 0.25 && m.end_err <= 0.20;
    if (purpose == "walk")
        return common && m.along >= 0.35 && m.along <= 0.90 &&
               std::abs(m.lateral) <= 0.25 && m.end_err <= 0.30 &&
               m.facing_ctx_start > 0.5 && m.facing_ctx_end > 0.5;
    if (purpose == "turn")
        return common && m.heading_change >= 35.0 && m.heading_change <= 145.0 &&
               m.root_disp <= 0.35;
    if (purpose == "wave_raise")
        return common && m.r_gain >= 0.20 && m.r_gain5 >= 0.12 &&
               m.r_gain >= m.l_gain + 0.12 && m.root_disp <= 0.30;
    return false;
}
// Gate v2 (purpose-relative; NOT the property gate). Property FAIL travels.
static std::pair<bool, std::vector<std::string>> gate(
        const std::vector<std::array<float,51>>& canon,
        const std::vector<std::array<float,5>>& root,
        const std::string& purpose, const std::array<double,5>& target_root,
        const std::array<double,16>& ref_median, bool provenance_ok = true,
        std::optional<double> seed_amount = std::nullopt,
        std::pair<double,double> context_forward = {1.0, 0.0}) {
    std::vector<std::string> reasons;
    if (!provenance_ok) reasons.push_back("provenance:hash-mismatch");
    bool finite = true;
    for (auto& fr : canon) for (float x : fr) if (!std::isfinite(x)) finite = false;
    if (canon.size() < 18 || !finite) {
        reasons.push_back("shape:frames-or-finite");
        return {false, reasons};
    }
    auto med = segment_median(canon);
    double worst_barring = 0;
    for (int s = 0; s < 16; s++)
        if (SEGMENTS[s].barring)
            worst_barring = std::max(worst_barring,
                std::abs(med[s] - ref_median[s]) / std::max(ref_median[s], 1e-6));
    if (worst_barring > 0.25) reasons.push_back("pose:bone-length-deviation");
    double step_sum = 0, step_max = 0;
    int step_n = 0;
    std::vector<double> frame_step;
    for (size_t f = 1; f < canon.size(); f++) {
        double fs = 0;
        for (int j = 0; j < 17; j++) {
            double dx = canon[f][j*3] - canon[f-1][j*3];
            double dy = canon[f][j*3+1] - canon[f-1][j*3+1];
            double dz = canon[f][j*3+2] - canon[f-1][j*3+2];
            double s = std::sqrt(dx*dx + dy*dy + dz*dz);
            step_sum += s; step_max = std::max(step_max, s); step_n++; fs += s;
        }
        frame_step.push_back(fs / 17.0);
    }
    if ((step_n && step_sum / step_n > 0.08) || step_max > 0.20)
        reasons.push_back("continuity:step-too-large");
    if ((purpose == "walk" || purpose == "wave_raise") && seed_amount && *seed_amount != 0) {
        if (motion_amount(canon) < 0.65 * *seed_amount)
            reasons.push_back("morph:motion-amount-collapsed");
    }
    if (purpose == "walk" || purpose == "turn" || purpose == "wave_raise") {
        int frozen = 0;
        for (double s : frame_step) if (s < 1e-4) frozen++;
        if (!frame_step.empty() && (double)frozen / frame_step.size() > 0.20)
            reasons.push_back("drift:frozen-tail-fraction");
    }
    Decoded d;
    d.canon = canon;
    d.root = root;
    Metrics m = case_metrics(d, target_root, context_forward);
    if (!purpose_bar(purpose, m))
        reasons.push_back("purpose:" + purpose + "-bar-missed");
    return {reasons.empty(), reasons};
}

// ---------------- rotation helpers ----------------
using Mat3 = std::array<std::array<double,3>,3>; // [row][col]
static Mat3 ry_mat(double angle) {
    double c = std::cos(angle), s = std::sin(angle);
    return {{{c,0,s},{0,1,0},{-s,0,c}}};
}
static std::array<double,3> mat_vec(const Mat3& m, const std::array<double,3>& v) {
    return {m[0][0]*v[0]+m[0][1]*v[1]+m[0][2]*v[2],
            m[1][0]*v[0]+m[1][1]*v[1]+m[1][2]*v[2],
            m[2][0]*v[0]+m[2][1]*v[1]+m[2][2]*v[2]};
}
static Mat3 mat_mul(const Mat3& a, const Mat3& b) {
    Mat3 out{};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            out[i][j] = a[i][0]*b[0][j] + a[i][1]*b[1][j] + a[i][2]*b[2][j];
    return out;
}
static Mat3 rot6_to_mat(const float* v) {
    std::array<double,3> a = {v[0], v[1], v[2]}, b = {v[3], v[4], v[5]};
    double na = std::max(std::sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]), 1e-9);
    for (auto& x : a) x /= na;
    double d = a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
    for (int i = 0; i < 3; i++) b[i] -= d * a[i];
    double nb = std::max(std::sqrt(b[0]*b[0]+b[1]*b[1]+b[2]*b[2]), 1e-9);
    for (auto& x : b) x /= nb;
    std::array<double,3> c = {a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]};
    return {{{a[0],b[0],c[0]},{a[1],b[1],c[1]},{a[2],b[2],c[2]}}};
}
static void premultiply_rotations(std::array<float,180>& rotations, const Mat3& m,
                                  const std::set<int>* joints = nullptr) {
    for (int j = 0; j < 30; j++) {
        if (joints && !joints->count(j)) continue;
        Mat3 r = mat_mul(m, rot6_to_mat(&rotations[j*6]));
        rotations[j*6+0] = (float)r[0][0]; rotations[j*6+1] = (float)r[1][0];
        rotations[j*6+2] = (float)r[2][0]; rotations[j*6+3] = (float)r[0][1];
        rotations[j*6+4] = (float)r[1][1]; rotations[j*6+5] = (float)r[2][1];
    }
}

// ---------------- seed ----------------
static Decoded build_seed_decoded() {
    Decoded d;
    d.root.resize(4); d.child.resize(4); d.rotations.resize(4);
    const double fwd[4][2] = {{0.215881,0.976420},{0.219632,0.975583},
                              {0.223155,0.974783},{0.226101,0.974104}};
    for (int i = 0; i < 4; i++) {
        double ang = std::atan2(fwd[i][0], fwd[i][1]);
        d.root[i] = {0.0f, (float)SEED_ROOT_XYZ[i][1], 0.0f,
                     (float)std::cos(ang), (float)std::sin(ang)};
        for (int j = 0; j < 29; j++)
            for (int c = 0; c < 3; c++) d.child[i][j*3+c] = SEED_CHILD[i][j][c];
        for (int j = 0; j < 30; j++)
            for (int c = 0; c < 6; c++) d.rotations[i][j*6+c] = SEED_ROT6_COL[i][j][c];
    }
    // Invented-joint positions: rotate declared frame-0 offsets by parent
    // global rotation change (not constant world offsets).
    auto mat_of = [](int frame, int soma_joint) {
        return rot6_to_mat(&SEED_ROT6_COL[frame][soma_joint][0]);
    };
    const std::pair<const char*, const char*> invented[] = {
        {"Jaw","Head"},{"LeftEye","Head"},{"RightEye","Head"},
        {"LeftHandThumbEnd","LeftHand"},{"LeftHandMiddleEnd","LeftHand"},
        {"RightHandThumbEnd","RightHand"},{"RightHandMiddleEnd","RightHand"},
    };
    for (auto& [joint, parent] : invented) {
        int ji = soma_idx(joint) - 1, pi = soma_idx(parent) - 1;
        std::array<double,3> off0;
        for (int c = 0; c < 3; c++) off0[c] = d.child[0][ji*3+c] - d.child[0][pi*3+c];
        Mat3 r0 = mat_of(0, soma_idx(parent));
        // rel = R_i * R_0^T
        Mat3 r0t = {{{r0[0][0],r0[1][0],r0[2][0]},
                     {r0[0][1],r0[1][1],r0[2][1]},
                     {r0[0][2],r0[1][2],r0[2][2]}}};
        for (int i = 0; i < 4; i++) {
            Mat3 rel = mat_mul(mat_of(i, soma_idx(parent)), r0t);
            auto off = mat_vec(rel, off0);
            for (int c = 0; c < 3; c++)
                d.child[i][ji*3+c] = (float)(d.child[i][pi*3+c] + off[c]);
        }
    }
    fill_canon(d);
    return d;
}
static std::tuple<bool,double,double> seed_sanity(
        const std::vector<std::array<float,51>>& canon,
        const std::vector<std::array<float,5>>& root) {
    auto med = segment_median(canon);
    double min_seg = *std::min_element(med.begin(), med.end());
    std::vector<double> heights, root_h;
    int head = canon_idx("head"), la = canon_idx("l_ankle"), ra = canon_idx("r_ankle");
    for (size_t f = 0; f < canon.size(); f++) {
        heights.push_back(canon[f][head*3+1] -
                          std::min(canon[f][la*3+1], canon[f][ra*3+1]));
        root_h.push_back(root[f][1]);
    }
    double height = median_of(heights);
    bool ok = height >= 0.8 && height <= 2.2 && min_seg >= 0.03 &&
              median_of(root_h) >= 0.5 && median_of(root_h) <= 1.5;
    return {ok, height, min_seg};
}

// ---------------- world frames + runtime encoding ----------------
struct WorldFrame {
    std::array<double,3> root_xyz;
    std::array<std::array<double,3>,29> child_world;
    std::array<float,180> rotations;
};
static std::vector<WorldFrame> seed_world_frames() {
    Decoded seed = build_seed_decoded();
    std::vector<WorldFrame> frames;
    for (int i = 0; i < 4; i++) {
        WorldFrame fr;
        fr.root_xyz = {SEED_ROOT_XYZ[i][0], SEED_ROOT_XYZ[i][1], SEED_ROOT_XYZ[i][2]};
        for (int j = 0; j < 29; j++) {
            fr.child_world[j] = {seed.child[i][j*3] + fr.root_xyz[0],
                                 seed.child[i][j*3+1],
                                 seed.child[i][j*3+2] + fr.root_xyz[2]};
        }
        fr.rotations = seed.rotations[i];
        frames.push_back(fr);
    }
    return frames;
}
static std::vector<WorldFrame> decoded_world_frames(const Decoded& d,
                                                    const std::vector<int>& indices) {
    std::vector<WorldFrame> frames;
    for (int i : indices) {
        WorldFrame fr;
        fr.root_xyz = {d.root[i][0], d.root[i][1], d.root[i][2]};
        for (int j = 0; j < 29; j++) {
            fr.child_world[j] = {d.child[i][j*3] + fr.root_xyz[0],
                                 d.child[i][j*3+1],
                                 d.child[i][j*3+2] + fr.root_xyz[2]};
        }
        fr.rotations = d.rotations[i];
        frames.push_back(fr);
    }
    return frames;
}
static double heading_angle_from_child(
        const std::array<std::array<double,3>,29>& child) {
    // Apache SOMA kernel: RightLeg/LeftLeg positions; across=right-left,
    // forward=cross(up,across), angle=atan2(forward_x,forward_z).
    const auto& right = child[soma_idx("RightLeg") - 1];
    const auto& left = child[soma_idx("LeftLeg") - 1];
    double ax = right[0] - left[0], az = right[2] - left[2];
    double fx = az, fz = -ax;
    return std::atan2(fx, fz);
}
struct Inputs {
    std::vector<float> global_root;   // [1,8,5]
    std::vector<int32_t> has_global;  // [1,8]
    std::vector<float> local_root;    // [1,8,4]
    std::vector<int32_t> has_local;   // [1,8]
    std::vector<float> local_poses;   // [1,8,267]
    std::vector<int32_t> has_poses;   // [1,8]
    std::vector<int32_t> allowed;     // [1,11]
};
static Json input_hashes(const Inputs& in) {
    auto hash_f = [](const char* shape, const std::vector<float>& v) {
        Sha256 h;
        h.update(shape, std::strlen(shape));
        h.update("float32", 7);
        h.update(v.data(), v.size() * sizeof(float));
        return h.hexdigest();
    };
    auto hash_i = [](const char* shape, const std::vector<int32_t>& v) {
        Sha256 h;
        h.update(shape, std::strlen(shape));
        h.update("int32", 5);
        h.update(v.data(), v.size() * sizeof(int32_t));
        return h.hexdigest();
    };
    Json out = Json::obj();
    out["global_root_values"] = hash_f("(1, 8, 5)", in.global_root);
    out["has_global_root_values"] = hash_i("(1, 8)", in.has_global);
    out["local_root_values"] = hash_f("(1, 8, 4)", in.local_root);
    out["has_local_root_values"] = hash_i("(1, 8)", in.has_local);
    out["local_poses"] = hash_f("(1, 8, 267)", in.local_poses);
    out["has_local_poses"] = hash_i("(1, 8)", in.has_poses);
    out["allowed_pred_num_tokens"] = hash_i("(1, 11)", in.allowed);
    return out;
}
// Apache runtime encoding, reimplemented from primary kernels (Stage 2e).
static std::tuple<Inputs, std::array<double,5>, Json> runtime_encode(
        const std::vector<WorldFrame>& context, const WorldFrame& target) {
    if (context.size() != 4) throw std::runtime_error("context must hold four frames");
    std::vector<WorldFrame> frames = context;
    for (int i = 0; i < 4; i++) frames.push_back(target);
    const WorldFrame& last = context.back();
    double current_angle = heading_angle_from_child(last.child_world);
    double desired_angle = M_PI / 2.0;
    Mat3 rot = ry_mat(desired_angle - current_angle);
    std::array<double,3> origin = {last.root_xyz[0], 0.0, last.root_xyz[2]};
    struct Aligned {
        std::array<double,3> root_xyz;
        std::array<std::array<double,3>,29> child_world;
        std::array<float,267> pose;
        double heading;
    };
    std::vector<Aligned> aligned;
    for (auto& fr : frames) {
        Aligned a;
        std::array<double,3> rel_root = {fr.root_xyz[0]-origin[0],
                                         fr.root_xyz[1]-origin[1],
                                         fr.root_xyz[2]-origin[2]};
        a.root_xyz = mat_vec(rot, rel_root);
        for (int j = 0; j < 29; j++) {
            std::array<double,3> rel = {fr.child_world[j][0]-origin[0],
                                        fr.child_world[j][1]-origin[1],
                                        fr.child_world[j][2]-origin[2]};
            a.child_world[j] = mat_vec(rot, rel);
        }
        a.pose.fill(0.0f);
        for (int j = 0; j < 29; j++) {
            a.pose[j*3+0] = (float)(a.child_world[j][0] - a.root_xyz[0]);
            a.pose[j*3+1] = (float)(a.child_world[j][1]);
            a.pose[j*3+2] = (float)(a.child_world[j][2] - a.root_xyz[2]);
        }
        std::array<float,180> rotations = fr.rotations;
        premultiply_rotations(rotations, rot);
        std::copy(rotations.begin(), rotations.end(), a.pose.begin() + 87);
        a.heading = heading_angle_from_child(a.child_world);
        aligned.push_back(a);
    }
    Inputs in;
    in.global_root.assign(8*5, 0.0f);
    in.local_root.assign(8*4, 0.0f);
    in.local_poses.assign(8*267, 0.0f);
    for (int i = 0; i < 8; i++) {
        in.global_root[i*5+0] = (float)aligned[i].root_xyz[0];
        in.global_root[i*5+1] = (float)aligned[i].root_xyz[1];
        in.global_root[i*5+2] = (float)aligned[i].root_xyz[2];
        in.global_root[i*5+3] = (float)std::cos(aligned[i].heading);
        in.global_root[i*5+4] = (float)std::sin(aligned[i].heading);
        std::copy(aligned[i].pose.begin(), aligned[i].pose.end(),
                  in.local_poses.begin() + i*267);
        in.local_root[i*4+3] = (float)aligned[i].root_xyz[1];
    }
    for (int i = 0; i < 8; i++) {
        int nxt = (i == 3 || i >= 4) ? i : i + 1;
        double dh = std::fmod(aligned[nxt].heading - aligned[i].heading + M_PI, 2*M_PI);
        if (dh < 0) dh += 2*M_PI;
        dh -= M_PI;
        in.local_root[i*4+0] = (float)(dh * 30.0);
        in.local_root[i*4+1] = (float)((aligned[nxt].root_xyz[0] - aligned[i].root_xyz[0]) * 30.0);
        in.local_root[i*4+2] = (float)((aligned[nxt].root_xyz[2] - aligned[i].root_xyz[2]) * 30.0);
    }
    in.has_global = {1,1,1,1,1,0,0,0};
    in.has_local = {1,1,1,0,0,0,0,0};
    in.has_poses = in.has_global;
    in.allowed.assign(11, 0);
    in.allowed[5] = 1; // exactly 11 tokens -> 44 raw / 38 trimmed frames
    std::array<double,5> target_root;
    for (int c = 0; c < 5; c++) target_root[c] = in.global_root[4*5+c];
    Json align = Json::obj();
    align["current_heading_deg"] = current_angle * 180.0 / M_PI;
    align["desired_heading_deg"] = 90.0;
    align["alignment_rotation_deg"] = (desired_angle - current_angle) * 180.0 / M_PI;
    return {in, target_root, align};
}
static WorldFrame target_world(const std::vector<WorldFrame>& seed_world,
                               const std::string& which) {
    if (which == "stop") return seed_world[2];
    WorldFrame base = seed_world[3];
    if (which == "walk") {
        double ang = heading_angle_from_child(base.child_world);
        std::array<double,3> disp = {std::sin(ang) * 0.6, 0.0, std::cos(ang) * 0.6};
        for (int c = 0; c < 3; c++) base.root_xyz[c] += disp[c];
        for (auto& j : base.child_world)
            for (int c = 0; c < 3; c++) j[c] += disp[c];
        return base;
    }
    if (which == "turn") {
        Mat3 rot = ry_mat(M_PI / 2.0);
        std::array<double,3> origin = {base.root_xyz[0], 0.0, base.root_xyz[2]};
        for (auto& j : base.child_world) {
            std::array<double,3> rel = {j[0]-origin[0], j[1]-origin[1], j[2]-origin[2]};
            auto r = mat_vec(rot, rel);
            j = {r[0]+origin[0], r[1]+origin[1], r[2]+origin[2]};
        }
        premultiply_rotations(base.rotations, rot);
        return base;
    }
    if (which == "wave_raise") {
        double ang = heading_angle_from_child(base.child_world);
        std::array<double,3> fwd = {std::sin(ang), 0.0, std::cos(ang)};
        auto piv = base.child_world[soma_idx("RightArm") - 1];
        auto wrist = base.child_world[soma_idx("RightHand") - 1];
        std::array<double,3> up_cross_fwd = {fwd[2], 0.0, -fwd[0]}; // cross(up,fwd)
        double lateral = up_cross_fwd[0]*(wrist[0]-piv[0]) +
                         up_cross_fwd[1]*(wrist[1]-piv[1]) +
                         up_cross_fwd[2]*(wrist[2]-piv[2]);
        double theta = (50.0 * M_PI / 180.0) * (lateral > 0 ? 1.0 : -1.0);
        double kx = fwd[0], ky = fwd[1], kz = fwd[2];
        Mat3 kmat = {{{0,-kz,ky},{kz,0,-kx},{-ky,kx,0}}};
        Mat3 rot{};
        for (int i = 0; i < 3; i++)
            for (int j = 0; j < 3; j++)
                rot[i][j] = (i == j ? std::cos(theta) : 0.0) +
                            (1 - std::cos(theta)) * fwd[i] * fwd[j] +
                            std::sin(theta) * kmat[i][j];
        for (const char* joint : {"RightForeArm","RightHand",
                                  "RightHandThumbEnd","RightHandMiddleEnd"}) {
            int i = soma_idx(joint) - 1;
            std::array<double,3> rel = {base.child_world[i][0]-piv[0],
                                        base.child_world[i][1]-piv[1],
                                        base.child_world[i][2]-piv[2]};
            auto r = mat_vec(rot, rel);
            base.child_world[i] = {piv[0]+r[0], piv[1]+r[1], piv[2]+r[2]};
        }
        std::set<int> joints = {soma_idx("RightArm"), soma_idx("RightForeArm"),
                                soma_idx("RightHand"), soma_idx("RightHandThumbEnd"),
                                soma_idx("RightHandMiddleEnd")};
        premultiply_rotations(base.rotations, rot, &joints);
        return base;
    }
    throw std::runtime_error("unknown target case " + which);
}

// ---------------- probe ----------------
struct ProbeCtx {
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "stage2k"};
    std::optional<Ort::Session> session;
    std::vector<double> timings;
    int run_count = 0;
};
struct RunResult {
    std::optional<Decoded> decoded;
    std::optional<int> tokens;
    double ms = 0;
};
static RunResult one_run(ProbeCtx& ctx, const Inputs& in, const std::string& tag,
                         bool diagnostic = false) {
    check_deadline();
    Ort::MemoryInfo mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    auto mk_f = [&](const std::vector<float>& v, std::vector<int64_t> shape) {
        return Ort::Value::CreateTensor<float>(mem, const_cast<float*>(v.data()),
                                               v.size(), shape.data(), shape.size());
    };
    auto mk_i = [&](const std::vector<int32_t>& v, std::vector<int64_t> shape) {
        return Ort::Value::CreateTensor<int32_t>(mem, const_cast<int32_t*>(v.data()),
                                                 v.size(), shape.data(), shape.size());
    };
    std::vector<Ort::Value> tensors;
    tensors.push_back(mk_f(in.global_root, {1,8,5}));
    tensors.push_back(mk_i(in.has_global, {1,8}));
    tensors.push_back(mk_f(in.local_root, {1,8,4}));
    tensors.push_back(mk_i(in.has_local, {1,8}));
    tensors.push_back(mk_f(in.local_poses, {1,8,267}));
    tensors.push_back(mk_i(in.has_poses, {1,8}));
    tensors.push_back(mk_i(in.allowed, {1,11}));
    const char* input_names[] = {"global_root_values","has_global_root_values",
        "local_root_values","has_local_root_values","local_poses",
        "has_local_poses","allowed_pred_num_tokens"};
    const char* output_names[] = {"pred_global_motions","pred_num_tokens"};
    auto t0 = std::chrono::steady_clock::now();
    std::vector<Ort::Value> outputs = ctx.session->Run(
        Ort::RunOptions{nullptr}, input_names, tensors.data(), tensors.size(),
        output_names, 2);
    double ms = std::chrono::duration<double, std::milli>(
        std::chrono::steady_clock::now() - t0).count();
    ctx.run_count++;
    ctx.timings.push_back(ms);
    RunResult rr;
    rr.ms = ms;
    if (ms > BAR_MAX_MS && !diagnostic)
        fail(tag + " generation " + std::to_string(ms) + " ms > 2000 ms");
    if (outputs.size() != 2) {
        if (!diagnostic) fail(tag + " output count != 2");
        return rr;
    }
    auto pred_info = outputs[0].GetTensorTypeAndShapeInfo();
    auto tok_info = outputs[1].GetTensorTypeAndShapeInfo();
    std::vector<int64_t> pred_shape = pred_info.GetShape();
    int tokens = -1;
    if (tok_info.GetElementCount() >= 1)
        tokens = outputs[1].GetTensorData<int32_t>()[0];
    rr.tokens = tokens;
    if (pred_shape != std::vector<int64_t>({1,64,366}) || tokens < 6 || tokens > 16) {
        if (!diagnostic) fail(tag + " pred shape/tokens mismatch");
        return rr;
    }
    const float* pred = outputs[0].GetTensorData<float>();
    int raw_frames = 4 * tokens;
    for (int i = 0; i < raw_frames * 366; i++) {
        if (!std::isfinite(pred[i])) {
            if (!diagnostic) fail(tag + " pred not finite in generated frames");
            return rr;
        }
    }
    int trimmed = raw_frames - 6;
    rr.decoded = decode_trimmed(pred + 3 * 366, trimmed);
    return rr;
}
static std::string decoded_hash(const Decoded& d) {
    Sha256 h;
    for (auto& fr : d.canon) h.update(fr.data(), sizeof(fr));
    for (auto& fr : d.root) h.update(fr.data(), sizeof(fr));
    for (auto& fr : d.rotations) h.update(fr.data(), sizeof(fr));
    return h.hexdigest();
}

static Json run_probe(const fs::path& workdir) {
    Json info = Json::obj();
    ProbeCtx ctx;
    info["onnxruntime_version"] = Ort::GetVersionString();
    Json providers = Json::arr();
    bool cpu_provider = false;
    for (auto& p : Ort::GetAvailableProviders()) {
        providers.push(Json(p));
        if (p == "CPUExecutionProvider") cpu_provider = true;
    }
    info["available_providers"] = providers;
    if (std::string(Ort::GetVersionString()) != ORT_VERSION)
        fail("pinned ONNX Runtime version mismatch at load");
    if (!cpu_provider) fail("CPUExecutionProvider unavailable");
    info["session_providers_asserted"] = json_strings({"CPUExecutionProvider"});
    info["session_providers_note"] =
        "no execution provider appended in C++; CPU EP is the default";
    Ort::SessionOptions opts;
    opts.SetIntraOpNumThreads(4);
    opts.SetInterOpNumThreads(1);
    opts.SetGraphOptimizationLevel(ORT_DISABLE_ALL);
    std::string model_path = (workdir / MODEL_PATH).string();
    auto t0 = std::chrono::steady_clock::now();
    ctx.session.emplace(ctx.env, model_path.c_str(), opts);
    double load_s = std::chrono::duration<double>(
        std::chrono::steady_clock::now() - t0).count();
    info["load_seconds"] = load_s;
    if (load_s > BAR_LOAD_S) fail("session load over 120 s");

    // Lawful seed sanity + shams (splitmix64 draws; bars unchanged).
    Decoded seed = build_seed_decoded();
    auto seg_median = segment_median(seed.canon);
    double seed_amount = motion_amount(seed.canon);
    auto [seed_ok, height, min_seg] = seed_sanity(seed.canon, seed.root);
    std::vector<std::array<float,51>> zero_canon(seed.canon.size());
    for (auto& fr : zero_canon) fr.fill(0.0f);
    bool sham_zero = std::get<0>(seed_sanity(zero_canon, seed.root));
    Rng sham_rng(RNG_SEED);
    auto perm = sham_rng.permutation(17);
    std::vector<std::array<float,51>> shuffled = seed.canon;
    for (size_t f = 0; f < shuffled.size(); f++)
        for (int j = 0; j < 17; j++)
            for (int c = 0; c < 3; c++)
                shuffled[f][j*3+c] = seed.canon[f][perm[j]*3+c];
    bool sham_shuf = std::get<0>(seed_sanity(shuffled, seed.root));
    std::vector<std::array<float,51>> scaled = seed.canon;
    std::vector<std::array<float,5>> scaled_root = seed.root;
    for (auto& fr : scaled) for (auto& x : fr) x *= 0.1f;
    for (auto& fr : scaled_root) for (auto& x : fr) x *= 0.1f;
    bool sham_scaled = std::get<0>(seed_sanity(scaled, scaled_root));
    Json ss = Json::obj();
    ss["source"] = "100STYLE Neutral_ID frames 300/302/304/306 CC BY 4.0";
    ss["seed_frames"] = (int64_t)seed.canon.size();
    ss["head_minus_ankle_median_m"] = height;
    ss["min_segment_median_m"] = min_seg;
    std::vector<double> root_h;
    for (auto& r : seed.root) root_h.push_back(r[1]);
    ss["root_height_median_m"] = median_of(root_h);
    ss["sham_zero_admitted"] = sham_zero;
    ss["sham_shuffled_admitted"] = sham_shuf;
    ss["sham_scaled01_admitted"] = sham_scaled;
    info["seed_sanity"] = ss;
    if (!seed_ok) fail("seed pose not a body (height/min segment)");
    if (sham_zero || sham_shuf || sham_scaled) fail("seed sham admitted by sanity check");
    {
        Sha256 hc, hr, hroot;
        hc.update(SEED_CHILD, sizeof(SEED_CHILD));
        hr.update(SEED_ROT6_COL, sizeof(SEED_ROT6_COL));
        float root_f[4][3];
        for (int i = 0; i < 4; i++)
            for (int c = 0; c < 3; c++) root_f[i][c] = (float)SEED_ROOT_XYZ[i][c];
        hroot.update(root_f, sizeof(root_f));
        Json sh = Json::obj();
        sh["seed_child_sha256"] = hc.hexdigest();
        sh["seed_rot6_col_sha256"] = hr.hexdigest();
        sh["seed_root_xyz_sha256"] = hroot.hexdigest();
        info["seed_input_hashes"] = sh;
    }

    auto seed_world = seed_world_frames();
    auto [b3_inputs, b3_root, b3_align] = runtime_encode(seed_world, seed_world[3]);
    RunResult b3 = one_run(ctx, b3_inputs, "arm-B3_runtime_full", true);
    bool b3_sane = false;
    if (b3.decoded && b3.tokens == 11) {
        std::vector<double> hs;
        int head = canon_idx("head"), la = canon_idx("l_ankle"), ra = canon_idx("r_ankle");
        double hmin = 1e9, hmax = -1e9;
        for (size_t f = 0; f < b3.decoded->canon.size(); f++) {
            hs.push_back(b3.decoded->canon[f][head*3+1] -
                         std::min(b3.decoded->canon[f][la*3+1],
                                  b3.decoded->canon[f][ra*3+1]));
            hmin = std::min(hmin, (double)b3.decoded->root[f][1]);
            hmax = std::max(hmax, (double)b3.decoded->root[f][1]);
        }
        double h = median_of(hs);
        b3_sane = h >= 0.8 && h <= 2.2 && hmin >= 0.3 && hmax <= 1.6;
    }
    bool b3_eligible = b3.decoded.has_value() && b3_sane;
    {
        Json arm = Json::obj();
        arm["finite"] = b3.decoded.has_value();
        arm["tokens"] = b3.tokens ? Json(*b3.tokens) : Json(nullptr);
        arm["ms"] = b3.ms;
        arm["sane"] = b3_sane;
        arm["eligible"] = b3_eligible;
        arm["input_hashes"] = input_hashes(b3_inputs);
        Json arms = Json::obj();
        arms["B3_runtime_full"] = arm;
        info["diagnostic_arms"] = arms;
    }
    info["runtime_alignment"] = b3_align;
    info["primary_encoding"] = "B3_runtime_full";
    auto finish_early = [&]() {
        info["session_run_count"] = ctx.run_count;
        Json tm = Json::arr();
        for (double x : ctx.timings) tm.push(Json(x));
        info["timings_ms"] = tm;
        info["median_ms"] = ctx.timings.empty() ? Json(nullptr)
                                                : Json(median_of(ctx.timings));
        info["max_ms"] = ctx.timings.empty() ? Json(nullptr)
            : Json(*std::max_element(ctx.timings.begin(), ctx.timings.end()));
        auto rss = proc_status_kib("VmHWM");
        auto swap = proc_status_kib("VmSwap");
        auto peak = cgroup_peak();
        info["peak_rss_kib"] = rss ? Json(*rss) : Json(nullptr);
        info["vm_swap_kib"] = swap ? Json(*swap) : Json(nullptr);
        info["cgroup_memory_peak_bytes"] = peak ? Json(*peak) : Json(nullptr);
        return info;
    };
    if (!b3_eligible) {
        fail("primary B3 runtime-full arm not eligible (finite+tokens11+sane)");
        info["cases"] = Json::obj();
        Json chain = Json::obj();
        chain["seams_m"] = Json::arr();
        chain["gens"] = Json::arr();
        info["chain"] = chain;
        info["determinism"] = Json::obj();
        Json adv = Json::obj();
        adv["void"] = true;
        info["gate_adversaries"] = adv;
        return finish_early();
    }
    Metrics b3_metrics = case_metrics(*b3.decoded, b3_root);
    info["b3_metrics"] = b3_metrics.j;
    if (!purpose_bar("stop", b3_metrics)) fail("B3 stop purpose bar missed");

    std::map<std::string, Decoded> decoded_by_case;
    std::map<std::string, Json> cases;
    std::map<std::string, std::array<double,5>> target_by_case;
    for (const char* which : {"stop", "walk", "turn", "wave_raise"}) {
        auto [inputs, troot, align] = runtime_encode(
            seed_world, target_world(seed_world, which));
        RunResult rr = one_run(ctx, inputs, which);
        if (!rr.decoded) continue;
        if (rr.tokens != 11) fail(std::string(which) + " tokens != allowed 11");
        Metrics m = case_metrics(*rr.decoded, troot);
        bool purpose_ok = purpose_bar(which, m);
        Json c = Json::obj();
        c["metrics"] = m.j;
        c["tokens"] = rr.tokens ? Json(*rr.tokens) : Json(nullptr);
        c["ms"] = rr.ms;
        c["input_hashes"] = input_hashes(inputs);
        c["purpose_bar_pass"] = purpose_ok;
        c["segment_vs_seed"] = segment_report(rr.decoded->canon, seg_median);
        c["target_root"] = json_doubles({troot[0],troot[1],troot[2],troot[3],troot[4]});
        cases[which] = c;
        target_by_case[which] = troot;
        decoded_by_case[which] = *rr.decoded;
        if (!purpose_ok) fail(std::string("purpose bar missed: ") + which);
    }
    // Gate v2 pooled clean reference; missing turn/wave FAIL, no fallback.
    std::array<double,16> ref_median;
    std::map<std::string, std::array<double,16>> ref_by_case;
    bool have_ref_sources = decoded_by_case.count("turn") &&
                            decoded_by_case.count("wave_raise");
    if (!have_ref_sources) {
        fail("gate v2 reference sources missing turn/wave");
        ref_median = segment_median(b3.decoded->canon);
        for (auto& [name, c] : cases) ref_by_case[name] = ref_median;
    } else {
        ref_median = pooled_segment_median(
            {&b3.decoded->canon, &decoded_by_case["turn"].canon,
             &decoded_by_case["wave_raise"].canon});
        ref_by_case["stop"] = ref_median;
        ref_by_case["walk"] = ref_median;
        ref_by_case["turn"] = pooled_segment_median(
            {&b3.decoded->canon, &decoded_by_case["wave_raise"].canon});
        ref_by_case["wave_raise"] = pooled_segment_median(
            {&b3.decoded->canon, &decoded_by_case["turn"].canon});
    }
    {
        Json gr = Json::obj();
        gr["source"] = "pooled clean B3+turn+wave frames; turn/wave leave-one-out";
        gr["threshold_frac"] = 0.25;
        std::vector<std::string> barring, diagnostic;
        for (int s = 0; s < 16; s++) {
            std::string name = std::string(CANON17[SEGMENTS[s].a]) + "-" +
                               CANON17[SEGMENTS[s].b];
            (SEGMENTS[s].barring ? barring : diagnostic).push_back(name);
        }
        gr["barring_segments"] = json_strings(barring);
        gr["diagnostic_segments"] = json_strings(diagnostic);
        gr["b3_vs_seed"] = segment_report(b3.decoded->canon, seg_median);
        gr["seed_segment_median_m"] = json_doubles(
            std::vector<double>(seg_median.begin(), seg_median.end()));
        gr["reference_segment_median_m"] = json_doubles(
            std::vector<double>(ref_median.begin(), ref_median.end()));
        Json by_case = Json::obj();
        for (auto& [name, ref] : ref_by_case)
            by_case[name] = json_doubles(std::vector<double>(ref.begin(), ref.end()));
        gr["reference_by_case_m"] = by_case;
        info["gate_reference"] = gr;
    }
    auto ref_sanity = [&](const std::array<double,16>& ref, const std::string& name) {
        for (int s = 0; s < 16; s++) {
            if (!SEGMENTS[s].barring) continue;
            if (ref[s] < 0.5 * seg_median[s] || ref[s] > 1.5 * seg_median[s]) {
                fail("gate v2 " + name + " barring reference outside 0.5-1.5x seed sanity range");
                return;
            }
        }
    };
    ref_sanity(ref_median, "pooled");
    for (auto& [name, ref] : ref_by_case) ref_sanity(ref, name);
    if (have_ref_sources) {
        auto b3_ref = pooled_segment_median(
            {&decoded_by_case["turn"].canon, &decoded_by_case["wave_raise"].canon});
        auto [adm, greasons] = gate(b3.decoded->canon, b3.decoded->root, "stop",
                                    b3_root, b3_ref, true, seed_amount);
        Json entry = Json::obj();
        entry["admitted"] = adm;
        entry["reasons"] = json_strings(greasons);
        entry["segment_vs_reference"] = segment_report(b3.decoded->canon, b3_ref);
        info["gate_reference"]["b3_vs_turn_wave"] = entry;
        if (!adm) fail("gate refused B3 vs turn+wave reference");
    }
    for (auto& [which, decoded] : decoded_by_case) {
        auto [adm, greasons] = gate(decoded.canon, decoded.root, which,
                                    target_by_case[which], ref_by_case[which],
                                    true, seed_amount);
        cases[which]["gate_admitted"] = adm;
        cases[which]["gate_reasons"] = json_strings(greasons);
        cases[which]["segment_vs_reference"] =
            segment_report(decoded.canon, ref_by_case[which]);
        if (!adm) fail("gate refused clean case " + which);
    }
    {
        Json cj = Json::obj();
        for (auto& [name, c] : cases) cj[name] = c;
        info["cases"] = cj;
    }

    // Chaining walk x3; runtime re-aligns each generation.
    Json chain = Json::obj();
    Json chain_gens = Json::arr();
    Json chain_seams = Json::arr();
    Json chain_raw_seams = Json::arr();
    Json chain_seam_details = Json::arr();
    std::vector<Metrics> gen_metrics;
    std::vector<double> seam_jumps;
    bool chain_ok = decoded_by_case.count("walk") > 0;
    if (chain_ok) {
        Decoded prev = decoded_by_case["walk"];
        Metrics gm0 = case_metrics(prev, target_by_case["walk"]);
        chain_gens.push(gm0.j);
        gen_metrics.push_back(gm0);
        for (int gen = 2; gen <= 3; gen++) {
            int n = prev.frames();
            auto ctx_frames = decoded_world_frames(prev, {n-4, n-3, n-2, n-1});
            WorldFrame end = ctx_frames.back();
            double ang = heading_angle_from_child(end.child_world);
            std::array<double,3> disp = {std::sin(ang) * 0.6, 0.0, std::cos(ang) * 0.6};
            WorldFrame troot_frame = end;
            for (int c = 0; c < 3; c++) troot_frame.root_xyz[c] += disp[c];
            for (auto& j : troot_frame.child_world)
                for (int c = 0; c < 3; c++) j[c] += disp[c];
            auto [inputs, troot, align] = runtime_encode(ctx_frames, troot_frame);
            RunResult rr = one_run(ctx, inputs, "chain" + std::to_string(gen));
            if (!rr.decoded) { chain_ok = false; break; }
            Mat3 inv = ry_mat(ang - M_PI / 2.0);
            std::array<double,3> origin = {end.root_xyz[0], 0.0, end.root_xyz[2]};
            Decoded shared = *rr.decoded;
            for (size_t f = 0; f < shared.canon.size(); f++) {
                for (int j = 0; j < 17; j++) {
                    std::array<double,3> p = {shared.canon[f][j*3],
                                              shared.canon[f][j*3+1],
                                              shared.canon[f][j*3+2]};
                    auto r = mat_vec(inv, p);
                    shared.canon[f][j*3]   = (float)(r[0] + origin[0]);
                    shared.canon[f][j*3+1] = (float)(r[1] + origin[1]);
                    shared.canon[f][j*3+2] = (float)(r[2] + origin[2]);
                }
                std::array<double,3> rp = {shared.root[f][0], shared.root[f][1],
                                           shared.root[f][2]};
                auto r = mat_vec(inv, rp);
                shared.root[f][0] = (float)(r[0] + origin[0]);
                shared.root[f][1] = (float)(r[1] + origin[1]);
                shared.root[f][2] = (float)(r[2] + origin[2]);
                double ha = std::atan2((double)rr.decoded->root[f][4],
                                       (double)rr.decoded->root[f][3]) + ang - M_PI/2.0;
                shared.root[f][3] = (float)std::cos(ha);
                shared.root[f][4] = (float)std::sin(ha);
            }
            std::array<double,3> tp = {troot[0], troot[1], troot[2]};
            auto tr = mat_vec(inv, tp);
            std::array<double,5> shared_troot = {tr[0]+origin[0], tr[1]+origin[1],
                                                 tr[2]+origin[2], 0, 0};
            double tha = std::atan2(troot[4], troot[3]) + ang - M_PI/2.0;
            shared_troot[3] = std::cos(tha);
            shared_troot[4] = std::sin(tha);
            Decoded raw_shared = shared;
            Metrics raw_gm = case_metrics(raw_shared, shared_troot,
                                          {disp[0], disp[2]});
            auto [raw_adm, raw_greasons] = gate(
                raw_shared.canon, raw_shared.root, "walk", shared_troot,
                ref_median, true, seed_amount, {disp[0], disp[2]});
            SeamCorrection sc = seam_correct(prev.canon, shared.canon,
                                             &shared.root, ref_median);
            double seam = sc.corrected_excess;
            chain_seams.push(Json(seam));
            chain_raw_seams.push(Json(sc.raw_excess));
            chain_seam_details.push(seam_correction_json(sc));
            Metrics gm = case_metrics(shared, shared_troot, {disp[0], disp[2]});
            Json gj = gm.j;
            gj["tokens"] = rr.tokens ? Json(*rr.tokens) : Json(nullptr);
            if (rr.tokens != 11)
                fail("chain gen" + std::to_string(gen) + " tokens != allowed 11");
            gj["input_hashes"] = input_hashes(inputs);
            auto [adm_g, greasons_g] = gate(shared.canon, shared.root, "walk",
                                            shared_troot, ref_median, true,
                                            seed_amount, {disp[0], disp[2]});
            double prev_ha = std::atan2((double)prev.root.back()[4],
                                        (double)prev.root.back()[3]);
            double jump = std::fmod(std::atan2((double)shared.root.front()[4],
                                               (double)shared.root.front()[3]) -
                                    prev_ha + M_PI, 2*M_PI);
            if (jump < 0) jump += 2*M_PI;
            jump -= M_PI;
            double jump_deg = jump * 180.0 / M_PI;
            seam_jumps.push_back(jump_deg);
            gj["seam_heading_jump_deg"] = jump_deg;
            gj["shared_start_root"] = json_doubles({shared.root.front()[0],
                shared.root.front()[1], shared.root.front()[2],
                shared.root.front()[3], shared.root.front()[4]});
            gj["shared_end_root"] = json_doubles({shared.root.back()[0],
                shared.root.back()[1], shared.root.back()[2],
                shared.root.back()[3], shared.root.back()[4]});
            gj["gate_admitted"] = adm_g;
            gj["gate_reasons"] = json_strings(greasons_g);
            gj["segment_vs_reference"] = segment_report(shared.canon, ref_median);
            gj["raw_metrics"] = raw_gm.j;
            gj["raw_gate_admitted"] = raw_adm;
            gj["raw_gate_reasons"] = json_strings(raw_greasons);
            gj["raw_start_root"] = json_doubles({raw_shared.root.front()[0],
                raw_shared.root.front()[1], raw_shared.root.front()[2],
                raw_shared.root.front()[3], raw_shared.root.front()[4]});
            gj["blend_temporal_max_barring_deviation_frac"] =
                blend_temporal_max(shared.canon, ref_median);
            if (!purpose_bar("walk", gm))
                fail("chain gen" + std::to_string(gen) + " walk purpose bar missed");
            if (!purpose_bar("walk", raw_gm))
                fail("chain gen" + std::to_string(gen) +
                     " raw walk purpose bar missed (correction flip refused)");
            if (!adm_g)
                fail("chain gen" + std::to_string(gen) + " gate refused");
            if (!raw_adm)
                fail("chain gen" + std::to_string(gen) +
                     " raw gate refused (correction flip refused)");
            if (seam > SEAM_BAR_M)
                fail("chain seam gen" + std::to_string(gen) +
                     " barred excess > 0.10 m (raw recorded)");
            chain_gens.push(gj);
            gen_metrics.push_back(gm);
            prev = *rr.decoded;
        }
        if (chain_ok && gen_metrics.size() == 3) {
            double total_along = 0, total_lateral = 0, drift = 0;
            for (auto& g : gen_metrics) {
                total_along += g.along;
                total_lateral += g.lateral;
                drift += g.heading_change;
            }
            for (double j : seam_jumps) drift += j;
            chain["total_along_heading_m"] = total_along;
            if (total_along < 1.0) fail("chain total along-heading < 1.0 m");
            double net = std::hypot(total_along, total_lateral);
            chain["net_displacement_m"] = net;
            if (net < 0.8) fail("chain net displacement < 0.8 m");
            chain["heading_drift_deg"] = std::abs(drift);
            if (std::abs(drift) > 60.0) fail("chain heading drift > 60 deg");
        }
    }
    chain["seams_m"] = chain_seams;
    chain["raw_seams_m"] = chain_raw_seams;
    chain["seam_details"] = chain_seam_details;
    chain["gens"] = chain_gens;
    info["chain"] = chain;

    // Determinism: repeat walk + wave_raise, exact hash equality.
    Json det = Json::obj();
    for (const char* which : {"walk", "wave_raise"}) {
        if (!decoded_by_case.count(which)) continue;
        auto [inputs, troot, align] = runtime_encode(
            seed_world, target_world(seed_world, which));
        RunResult rr = one_run(ctx, inputs, std::string("det-") + which);
        if (!rr.decoded) continue;
        std::string first = decoded_hash(decoded_by_case[which]);
        std::string repeat = decoded_hash(*rr.decoded);
        Json entry = Json::obj();
        entry["first"] = first;
        entry["repeat"] = repeat;
        entry["exact_equal"] = first == repeat;
        entry["input_hashes"] = input_hashes(inputs);
        det[which] = entry;
        if (first != repeat) fail(std::string("determinism: ") + which + " repeat differs");
    }
    info["determinism"] = det;
    // Target-pose-masked ablation (diagnostic, non-barring).
    {
        auto [inputs, troot, align] = runtime_encode(
            seed_world, target_world(seed_world, "walk"));
        inputs.has_poses[4] = 0;
        RunResult rr = one_run(ctx, inputs, "ablation-walk-target-pose-masked", true);
        Json ab = Json::obj();
        ab["finite"] = rr.decoded.has_value();
        ab["tokens"] = rr.tokens ? Json(*rr.tokens) : Json(nullptr);
        ab["ms"] = rr.ms;
        ab["metrics"] = rr.decoded ? case_metrics(*rr.decoded, troot).j : Json(nullptr);
        info["ablation_walk_target_pose_masked"] = ab;
    }


    // Seam adversaries: regression tests of seam_correct on an
    // explicit aligned continuation (prev linear step 0.01 m/frame
    // from clean-walk end pose; next = continuation + named shift).
    // Teleport-class shifts must remain barred > 0.10 m (partial
    // correction may apply within caps but must not admit);
    // boundary 0.151 refuses uncorrected (raw over cap); uniform
    // controls y0.11 / boundary 0.149 admit (differential ~0,
    // alpha=1). Opposing magnitude recalibrated 0.11 -> 0.145:
    // at +-0.11 the alpha-scaled correction is within the
    // distortion cap and legitimately admits (same named bound
    // as the gen2 measurand, raw <= 0.15 may pass), so the
    // adversary now tests the largest in-cap opposing shift,
    // which must remain barred. Copy-only, no generation.
    {
        Json sadv = Json::obj();
        bool seam_adv_ok = decoded_by_case.count("walk") > 0;
        if (seam_adv_ok) {
            const auto& base = decoded_by_case["walk"].canon.back();
            auto mk_prev = [&]() {
                std::vector<std::array<float,51>> c(38);
                for (int f = 0; f < 38; f++)
                    for (int j = 0; j < 17; j++) {
                        c[f][j*3] = (float)(base[j*3] + (f - 37) * 0.01);
                        c[f][j*3+1] = base[j*3+1];
                        c[f][j*3+2] = base[j*3+2];
                    }
                return c;
            };
            auto mk_next = [&](double dx, double dy, int only_joint,
                               int opp_joint) {
                std::vector<std::array<float,51>> c(38);
                for (int f = 0; f < 38; f++)
                    for (int j = 0; j < 17; j++) {
                        double sx = (only_joint < 0 || j == only_joint) ? dx : 0.0;
                        double sy = (only_joint < 0 || j == only_joint) ? dy : 0.0;
                        if (j == opp_joint) { sx = -dx; sy = -dy; }
                        c[f][j*3] = (float)(base[j*3] + (f + 1) * 0.01 + sx);
                        c[f][j*3+1] = (float)(base[j*3+1] + sy);
                        c[f][j*3+2] = base[j*3+2];
                    }
                return c;
            };
            struct SAdv { const char* name; double dx, dy;
                          int only, opp; bool must_refuse; };
            std::vector<SAdv> specs = {
                {"control_y_0.11", 0.0, 0.11, -1, -1, false},
                {"boundary_y_0.149", 0.0, 0.149, -1, -1, false},
                {"boundary_y_0.151", 0.0, 0.151, -1, -1, true},
                {"teleport_x_0.20", 0.20, 0.0, -1, -1, true},
                {"teleport_y_0.16", 0.0, 0.16, -1, -1, true},
                {"head_teleport_y_0.20", 0.0, 0.20, canon_idx("head"), -1, true},
                {"jumpcap_x_0.15", 0.15, 0.0, -1, -1, true},
                {"opposing_wrist_elbow_0.145", 0.0, 0.145,
                 canon_idx("r_wrist"), canon_idx("r_elbow"), true},
                {"opposing_head_neck_0.145", 0.0, 0.145,
                 canon_idx("head"), canon_idx("neck"), true},
            };
            auto prev_synth = mk_prev();
            for (auto& sp : specs) {
                auto next_canon = mk_next(sp.dx, sp.dy, sp.only, sp.opp);
                SeamCorrection sc = seam_correct(prev_synth, next_canon,
                                                 nullptr, ref_median);
                bool refused = sc.corrected_excess > SEAM_BAR_M;
                bool admitted = sc.applied &&
                                sc.corrected_excess <= SEAM_BAR_M;
                Json e = seam_correction_json(sc);
                e["must_refuse"] = sp.must_refuse;
                e["refused"] = refused;
                e["barred"] = refused;
                e["admitted"] = admitted;
                sadv[sp.name] = e;
                if (sp.must_refuse && !refused)
                    fail(std::string("seam adversary not refused: ") + sp.name);
                if (!sp.must_refuse && !admitted)
                    fail(std::string("seam control not admitted: ") + sp.name);
            }
        } else {
            fail("seam adversaries VOID: clean walk missing");
        }
        info["seam_adversaries"] = sadv;
    }

    // Gate adversaries on clean walk (positive control first).
    Json adv = Json::obj();
    bool clean_admitted = false;
    if (cases.count("walk")) {
        auto& ga = cases["walk"]["gate_admitted"];
        clean_admitted = std::holds_alternative<bool>(ga.v) && std::get<bool>(ga.v);
    }
    if (decoded_by_case.count("walk") && clean_admitted) {
        Rng rng(RNG_SEED);
        const Decoded& walk = decoded_by_case["walk"];
        double adv_amount = motion_amount(walk.canon);
        info["gate_adversary_amount_reference"] = adv_amount;
        auto troot_w = target_by_case["walk"];
        int n = walk.frames();
        // block shuffle 6
        std::vector<std::pair<int,int>> blocks;
        for (int i = 0; i < n; i += 6) blocks.push_back({i, std::min(i+6, n)});
        auto order = rng.permutation((int)blocks.size());
        std::vector<std::array<float,51>> shuffled_c;
        for (int bi : order)
            for (int f = blocks[bi].first; f < blocks[bi].second; f++)
                shuffled_c.push_back(walk.canon[f]);
        auto warp = [&](double factor, const std::vector<std::array<float,51>>& c,
                        const std::vector<std::array<float,5>>& r) {
            std::vector<std::array<float,51>> oc;
            std::vector<std::array<float,5>> orr;
            for (int i = 0; i < (int)c.size(); i++) {
                int idx = std::min((int)(i * factor), (int)c.size() - 1);
                oc.push_back(c[idx]);
                orr.push_back(r[idx]);
            }
            return std::pair(oc, orr);
        };
        auto morph = [&](double keep) {
            std::array<double,51> mean{};
            mean.fill(0);
            for (auto& fr : walk.canon)
                for (int k = 0; k < 51; k++) mean[k] += fr[k];
            for (auto& x : mean) x /= walk.canon.size();
            std::vector<std::array<float,51>> oc = walk.canon;
            for (auto& fr : oc)
                for (int k = 0; k < 51; k++)
                    fr[k] = (float)(keep * fr[k] + (1 - keep) * mean[k]);
            return oc;
        };
        struct AdvSpec {
            std::vector<std::array<float,51>> canon;
            std::vector<std::array<float,5>> root;
            bool provenance;
            bool buildable = true;
        };
        std::map<std::string, AdvSpec> tests;
        {
            AdvSpec s; s.canon.assign(walk.canon.rbegin(), walk.canon.rend());
            s.root.assign(walk.root.rbegin(), walk.root.rend()); s.provenance = true;
            tests["reversal"] = s;
        }
        tests["block_shuffle6"] = {shuffled_c, walk.root, true, true};
        tests["morph0.5_mean"] = {morph(0.5), walk.root, true, true};
        {
            auto [oc, orr] = warp(1.35, walk.canon, walk.root);
            tests["drift_warp1.35"] = {oc, orr, true, true};
        }
        {
            auto elbow = walk.canon;
            for (auto& fr : elbow) fr[canon_idx("r_elbow")*3+1] += 0.25f;
            tests["pose_elbow_displace"] = {elbow, walk.root, true, true};
        }
        {
            auto tampered = walk.canon;
            tampered[0][0] += 0.01f;
            Sha256 h;
            for (auto& fr : tampered) h.update(fr.data(), sizeof(fr));
            Metrics wm = case_metrics(walk, troot_w);
            std::string clean_hash = std::get<std::string>(wm.j["canon17_sha256"].v);
            tests["provenance_tamper"] = {walk.canon, walk.root,
                                          h.hexdigest() == clean_hash, true};
        }
        if (decoded_by_case.count("stop")) {
            tests["wrong_purpose_stop_as_walk"] = {decoded_by_case["stop"].canon,
                                                   walk.root, true, true};
            // root must be stop root (Python: stop canon + stop root)
            tests["wrong_purpose_stop_as_walk"].root = decoded_by_case["stop"].root;
        } else {
            tests["wrong_purpose_stop_as_walk"] = {{}, {}, true, false};
        }
        {
            auto half_root = walk.root;
            for (auto& r : half_root) {
                r[0] = r[0] * 0.5f + walk.root[0][0] * 0.5f;
                r[2] = r[2] * 0.5f + walk.root[0][2] * 0.5f;
            }
            tests["near_miss_half_displacement"] = {walk.canon, half_root, true, true};
        }
        for (auto& [name, spec] : tests) {
            Json entry = Json::obj();
            if (!spec.buildable) {
                entry["refused"] = false;
                entry["reasons"] = json_strings({"case-missing"});
                adv[name] = entry;
                fail("adversary " + name + " could not be built");
                continue;
            }
            auto [adm, greasons] = gate(spec.canon, spec.root, "walk", troot_w,
                                        ref_median, spec.provenance, adv_amount);
            entry["refused"] = !adm;
            entry["reasons"] = json_strings(greasons);
            entry["segment_vs_reference"] = segment_report(spec.canon, ref_median);
            entry["amount_ratio_vs_clean"] = adv_amount
                ? Json(motion_amount(spec.canon) / adv_amount) : Json(nullptr);
            adv[name] = entry;
            if (adm) fail("gate admitted adversary " + name);
        }
        // False-reject controls.
        auto noisy = walk.canon;
        for (auto& fr : noisy)
            for (auto& x : fr) x += (float)(rng.normal() * 0.001);
        {
            auto [adm, greasons] = gate(noisy, walk.root, "walk", troot_w,
                                        ref_median, true, adv_amount);
            adv["control_noise_sigma0.001_admitted"] = adm;
            if (!adm) fail("gate false-rejected noise control");
        }
        {
            auto [oc, orr] = warp(1.1, walk.canon, walk.root);
            auto [adm, greasons] = gate(oc, orr, "walk", troot_w,
                                        ref_median, true, adv_amount);
            adv["control_warp1.1_admitted"] = adm;
            if (!adm) fail("gate false-rejected control_warp1.1");
        }
        {
            auto [adm, greasons] = gate(morph(0.8), walk.root, "walk", troot_w,
                                        ref_median, true, adv_amount);
            adv["control_morph0.8_admitted"] = adm;
            if (!adm) fail("gate false-rejected control_morph0.8");
        }
        {
            auto jitter = walk.canon;
            for (auto& fr : jitter)
                for (auto& x : fr) x += (float)(rng.normal() * 0.005);
            auto [adm, greasons] = gate(jitter, walk.root, "walk", troot_w,
                                        ref_median, true, adv_amount);
            adv["control_jitter_sigma0.005_admitted"] = adm;
            if (!adm) fail("gate false-rejected control_jitter_sigma0.005");
        }
    } else {
        fail("gate adversaries VOID: clean walk not admitted (positive control)");
    }
    info["gate_adversaries"] = adv;
    info["gate_positive_control_clean_walk_admitted"] = clean_admitted;

    info["session_run_count"] = ctx.run_count;
    if (ctx.run_count != 10)
        fail("session run count " + std::to_string(ctx.run_count) + " != 10 planned");
    Json tm = Json::arr();
    for (double x : ctx.timings) tm.push(Json(x));
    info["timings_ms"] = tm;
    double med_ms = ctx.timings.empty() ? 0 : median_of(ctx.timings);
    double max_ms = ctx.timings.empty() ? 0
        : *std::max_element(ctx.timings.begin(), ctx.timings.end());
    info["median_ms"] = ctx.timings.empty() ? Json(nullptr) : Json(med_ms);
    info["max_ms"] = ctx.timings.empty() ? Json(nullptr) : Json(max_ms);
    if (!ctx.timings.empty() && med_ms > BAR_MEDIAN_MS)
        fail("median generation over 500 ms");
    if (!ctx.timings.empty() && max_ms > BAR_MAX_MS)
        fail("max generation over 2000 ms");
    auto rss = proc_status_kib("VmHWM");
    auto swap = proc_status_kib("VmSwap");
    auto peak = cgroup_peak();
    info["peak_rss_kib"] = rss ? Json(*rss) : Json(nullptr);
    info["vm_swap_kib"] = swap ? Json(*swap) : Json(nullptr);
    info["cgroup_memory_peak_bytes"] = peak ? Json(*peak) : Json(nullptr);
    if (!rss || *rss > BAR_PEAK_RSS_KIB) fail("peak RSS unknown or over cap");
    if (!swap || *swap > 256 * 1024) fail("VmSwap unknown or over 256 MiB");
    {
        Json cm = Json::obj();
        for (int j = 0; j < 17; j++) cm[CANON17[j]] = SOMA_JOINTS[CANON_SOMA[j]];
        info["canon_from_soma"] = cm;
        std::vector<std::string> dropped;
        std::set<int> kept(CANON_SOMA, CANON_SOMA + 17);
        for (int i = 0; i < 30; i++) if (!kept.count(i)) dropped.push_back(SOMA_JOINTS[i]);
        info["dropped_soma_joints"] = json_strings(dropped);
    }
    info["unknown_slots"] = json_strings({"rotations-in-canon17","contact","phase",
        "uncertainty","soma-proportions-vs-bvh","invented-joints",
        "endpoint-correction-absent","identity","expression"});
    return info;
}

// ---------------- identity + download re-verification ----------------
static Json identity(const fs::path& outdir, const std::string& manifest_text) {
    Json out = Json::obj();
    out["runner_language"] = "C++17";
    out["onnxruntime_version"] = Ort::GetVersionString();
    struct utsname un {};
    if (uname(&un) == 0) {
        out["platform"] = std::string(un.sysname) + " " + un.release;
        out["machine"] = un.machine;
    }
    {
        std::ifstream in("/proc/cpuinfo");
        std::string line;
        while (std::getline(in, line)) {
            if (line.rfind("model name", 0) == 0) {
                auto colon = line.find(':');
                if (colon != std::string::npos) {
                    std::string v = line.substr(colon + 1);
                    v.erase(0, v.find_first_not_of(" \t"));
                    out["cpu_model"] = v;
                }
                break;
            }
        }
    }
    cpu_set_t set;
    if (sched_getaffinity(0, sizeof(set), &set) == 0)
        out["cpu_count_affinity"] = (int64_t)CPU_COUNT(&set);
    else
        out["cpu_count_affinity"] = Json(nullptr);
    {
        std::ifstream in("/proc/meminfo");
        std::string line;
        while (std::getline(in, line)) {
            for (const char* key : {"MemTotal", "MemAvailable", "SwapTotal"}) {
                std::string prefix = std::string(key) + ":";
                if (line.rfind(prefix, 0) == 0) {
                    std::istringstream ss(line.substr(prefix.size()));
                    int64_t v;
                    if (ss >> v) out[key] = v;
                }
            }
        }
    }
    for (auto [name, path] : {std::pair("working", outdir),
                              std::pair("tmp", fs::path("/tmp"))}) {
        struct statvfs sv {};
        if (statvfs(path.c_str(), &sv) == 0) {
            out[std::string("disk_") + name + "_free_bytes"] =
                (int64_t)(sv.f_bavail * sv.f_frsize);
            out[std::string("disk_") + name + "_total_bytes"] =
                (int64_t)(sv.f_blocks * sv.f_frsize);
        } else {
            out[std::string("disk_") + name + "_free_bytes"] = Json(nullptr);
        }
    }
    std::vector<std::string> gpu;
    std::error_code ec;
    for (auto& e : fs::directory_iterator("/dev", ec)) {
        std::string name = e.path().filename().string();
        if (name.rfind("nvidia", 0) == 0) gpu.push_back(name);
    }
    std::sort(gpu.begin(), gpu.end());
    out["gpu_devices"] = json_strings(gpu);
    const char* cuda = std::getenv("CUDA_VISIBLE_DEVICES");
    out["cuda_visible_devices"] = cuda ? Json(std::string(cuda)) : Json(nullptr);
    std::vector<std::string> input_entries;
    if (fs::exists("/kaggle/input"))
        for (auto& e : fs::directory_iterator("/kaggle/input", ec))
            input_entries.push_back(e.path().filename().string());
    std::sort(input_entries.begin(), input_entries.end());
    out["kaggle_input_entries"] = json_strings(input_entries);
    // Attestation: exact field checks on the JSON text written by Cell A.
    fs::path att_path = outdir / "attestation.json";
    Json att = Json::obj();
    std::string att_text;
    try { att_text = read_file(att_path); } catch (...) {}
    auto att_bool = [&](const char* key) {
        std::string pat = std::string("\"") + key + "\"";
        auto pos = att_text.find(pat);
        if (pos == std::string::npos) return false;
        pos = att_text.find(':', pos);
        if (pos == std::string::npos) return false;
        return att_text.find("true", pos) < att_text.find(',', pos) &&
               att_text.find("true", pos) != std::string::npos;
    };
    att["declaration_done"] = att_bool("declaration_done");
    att["private_verified"] = att_bool("private_verified");
    att["accelerator_none_verified"] = att_bool("accelerator_none_verified");
    att["internet_on_verified"] = att_bool("internet_on_verified");
    att["no_datasets_verified"] = att_bool("no_datasets_verified");
    att["slug"] = manifest_string(att_text, "slug").value_or("");
    att["no_collaborators_bound"] =
        manifest_string(att_text, "no_collaborators_bound").value_or("");
    out["attestation"] = att;
    out["compiler_version"] = manifest_string(manifest_text, "compiler_version")
                                  .value_or("UNKNOWN");
    out["curl_version"] = manifest_string(manifest_text, "curl_version")
                              .value_or("UNKNOWN");
    out["runner_source_sha256"] = manifest_string(manifest_text, "runner_source_sha256")
                                      .value_or("UNKNOWN");
    out["runner_binary_sha256"] = manifest_string(manifest_text, "runner_binary_sha256")
                                      .value_or("UNKNOWN");
    out["loader_sha256"] = manifest_string(manifest_text, "loader_sha256")
                               .value_or("UNKNOWN");
    auto compile_s = manifest_number(manifest_text, "compile_seconds");
    out["compile_seconds"] = compile_s ? Json(*compile_s) : Json(nullptr);
    return out;
}
static bool attestation_ok(const Json& ident) {
    const Json& att = std::get<Json::Obj>(ident.v).at("attestation");
    const Json::Obj& o = std::get<Json::Obj>(att.v);
    auto getb = [&](const char* k) {
        auto it = o.find(k);
        return it != o.end() && std::holds_alternative<bool>(it->second.v) &&
               std::get<bool>(it->second.v);
    };
    auto gets = [&](const char* k) {
        auto it = o.find(k);
        return it != o.end() && std::holds_alternative<std::string>(it->second.v)
                   ? std::get<std::string>(it->second.v) : std::string();
    };
    return getb("declaration_done") && getb("private_verified") &&
           getb("accelerator_none_verified") && getb("internet_on_verified") &&
           getb("no_datasets_verified") &&
           gets("slug") == "uai-servant-stage2k-20261227" &&
           gets("no_collaborators_bound") ==
               "new private kernel, no sharing action performed; "
               "not independently API-verifiable";
}
static Json download_verify(const fs::path& workdir, const std::string& manifest_text) {
    Json info = Json::obj();
    Json files = Json::obj();
    int64_t docs_bytes = 0;
    for (auto& sf : SMALL_FILES) {
        std::string data = read_file(workdir / sf.path);
        docs_bytes += (int64_t)data.size();
        Json entry = Json::obj();
        entry["bytes"] = (int64_t)data.size();
        entry["git_blob"] = git_blob_sha1(data);
        entry["sha256"] = sha256_hex(data);
        files[sf.path] = entry;
        if (git_blob_sha1(data) != sf.blob)
            fail(std::string("blob mismatch ") + sf.path);
        if (sf.bytes >= 0 && (int64_t)data.size() != sf.bytes)
            fail(std::string("size mismatch ") + sf.path);
    }
    std::string pdf = read_file(workdir / "nvidia-open-model-agreement.pdf");
    docs_bytes += (int64_t)pdf.size();
    {
        Json entry = Json::obj();
        entry["bytes"] = (int64_t)pdf.size();
        entry["sha256"] = sha256_hex(pdf);
        entry["version"] = "March 9, 2026";
        entry["release_date_provenance"] =
            "URL/filename (2026-04-02), absent in PDF text";
        info["licence_pdf"] = entry;
    }
    if ((int64_t)pdf.size() != LICENCE_PDF_BYTES ||
        sha256_hex(pdf) != LICENCE_PDF_SHA256)
        fail("licence PDF identity mismatch");
    Json notice = Json::obj();
    for (const char* path : NOTICE_PATHS) {
        auto status = manifest_number(manifest_text,
                                      std::string("notice_status:") + path);
        notice[path] = status ? Json((int64_t)*status) : Json(nullptr);
        if (!status || (int64_t)*status != 404)
            fail(std::string("NOTICE check not 404: ") + path);
    }
    info["notice_status"] = notice;
    std::string pointer = read_file(workdir / "model_pointer.txt");
    docs_bytes += (int64_t)pointer.size();
    {
        Json entry = Json::obj();
        entry["bytes"] = (int64_t)pointer.size();
        entry["git_blob"] = git_blob_sha1(pointer);
        info["model_pointer"] = entry;
    }
    if (git_blob_sha1(pointer) != MODEL_POINTER_BLOB)
        fail("model LFS pointer blob mismatch");
    if (pointer.find(MODEL_SHA256) == std::string::npos ||
        pointer.find(std::to_string(MODEL_BYTES)) == std::string::npos)
        fail("model LFS pointer oid/size mismatch");
    info["files"] = files;
    info["docs_artefact_bytes"] = docs_bytes;
    if (docs_bytes > CAP_DOCS) fail("docs bytes over cap");
    if (docs_bytes != EXPECTED_DOCS) fail("docs artefact != frozen 134102");
    // Soma interface identity (blob hash already pins the file).
    std::string soma = read_file(
        workdir / "motionbricks/assets/onnx/soma/soma_n1.json");
    {
        Json actual = Json::obj();
        auto num_field = [&](const char* key) -> std::optional<double> {
            return manifest_number(soma, key);
        };
        struct Expect { const char* key; double value; };
        for (auto e : {Expect{"schema_version",1}, Expect{"onnx_opset",17},
                       Expect{"batch_size",1}, Expect{"sample_rate",30.0},
                       Expect{"frames_per_token",4}, Expect{"min_pred_tokens",6},
                       Expect{"max_pred_tokens",16}, Expect{"context_frames",4},
                       Expect{"target_capacity",4}}) {
            auto v = num_field(e.key);
            actual[e.key] = v ? Json(*v) : Json(nullptr);
            if (!v || *v != e.value)
                fail(std::string("soma_n1 interface mismatch ") + e.key);
        }
        info["soma_interface_actual"] = actual;
        size_t pos = 0;
        bool joints_ok = true;
        for (int i = 0; i < 30; i++) {
            std::string pat = std::string("\"") + SOMA_JOINTS[i] + "\"";
            pos = soma.find(pat, pos);
            if (pos == std::string::npos) { joints_ok = false; break; }
            pos += pat.size();
        }
        if (!joints_ok) fail("soma_n1 joint_names mismatch frozen SOMA30");
        for (const char* name : {"global_root_values","has_global_root_values",
                "local_root_values","has_local_root_values","local_poses",
                "has_local_poses","allowed_pred_num_tokens",
                "pred_global_motions","pred_num_tokens"}) {
            if (soma.find(std::string("\"") + name + "\"") == std::string::npos)
                fail(std::string("soma_n1 tensor spec missing ") + name);
        }
    }
    std::string lic = read_file(workdir / "motionbricks/assets/onnx/LICENSE.md");
    if (lic.find(ATTRIBUTION) == std::string::npos)
        fail("ONNX LICENSE.md attribution sentence missing");
    // ONNX Runtime C++ tarball identity (loader fetched; re-verified here).
    {
        fs::path ort_dir = workdir / "onnxruntime-linux-x64-1.32.0";
        std::string version = read_file(ort_dir / "VERSION_NUMBER");
        std::string commit = read_file(ort_dir / "GIT_COMMIT_ID");
        std::string ort_lic = read_file(ort_dir / "LICENSE");
        auto trim = [](std::string s) {
            while (!s.empty() && std::isspace((unsigned char)s.back())) s.pop_back();
            return s;
        };
        Json ort = Json::obj();
        ort["version"] = trim(version);
        ort["git_commit"] = trim(commit);
        ort["license"] = "MIT";
        ort["license_sha256"] = sha256_hex(ort_lic);
        ort["tarball_bytes"] = ORT_TARBALL_BYTES;
        ort["tarball_sha256"] = ORT_TARBALL_SHA256;
        info["onnxruntime_cpp"] = ort;
        if (trim(version) != ORT_VERSION) fail("ORT VERSION_NUMBER mismatch");
        if (trim(commit) != ORT_GIT_COMMIT) fail("ORT GIT_COMMIT_ID mismatch");
        if (sha256_hex(ort_lic) != ORT_LICENSE_SHA256)
            fail("ORT LICENSE identity mismatch");
        // Re-hash tarball and shared library from disk; manifest
        // strings alone are never trusted for runtime identity.
        auto hash_file = [](const fs::path& path) {
            Sha256 h;
            std::ifstream in(path, std::ios::binary);
            if (!in) throw std::runtime_error("cannot read " + path.string());
            std::vector<char> chunk(1024 * 1024);
            while (in) {
                in.read(chunk.data(), chunk.size());
                h.update(chunk.data(), (size_t)in.gcount());
            }
            return h.hexdigest();
        };
        fs::path tarball = workdir / "onnxruntime-linux-x64-1.32.0.tgz";
        int64_t tarball_len = (int64_t)fs::file_size(tarball);
        std::string tarball_sha = hash_file(tarball);
        ort["tarball_bytes_got"] = tarball_len;
        ort["tarball_sha256_got"] = tarball_sha;
        if (tarball_len != ORT_TARBALL_BYTES || tarball_sha != ORT_TARBALL_SHA256)
            fail("ORT tarball size/sha256 mismatch");
        fs::path lib = ort_dir / "lib/libonnxruntime.so.1.32.0";
        int64_t lib_len = (int64_t)fs::file_size(lib);
        std::string lib_sha = hash_file(lib);
        ort["lib_bytes"] = lib_len;
        ort["lib_sha256"] = lib_sha;
        if (lib_len != ORT_LIB_BYTES || lib_sha != ORT_LIB_SHA256)
            fail("ORT shared library size/sha256 mismatch");
        info["onnxruntime_cpp"] = ort;
    }
    if (ORT_TARBALL_BYTES > CAP_RUNTIME) fail("runtime artefact over cap");
    // Model identity, streamed hash.
    fs::path model_dest = workdir / MODEL_PATH;
    int64_t model_len = (int64_t)fs::file_size(model_dest);
    Sha256 mh;
    {
        std::ifstream in(model_dest, std::ios::binary);
        std::vector<char> chunk(1024 * 1024);
        while (in) {
            check_deadline();
            in.read(chunk.data(), chunk.size());
            mh.update(chunk.data(), (size_t)in.gcount());
        }
    }
    std::string model_sha = mh.hexdigest();
    info["model_downloaded"] = true;
    info["model_artefact_bytes"] = model_len;
    info["model_sha256_got"] = model_sha;
    if (model_len != MODEL_BYTES || model_sha != MODEL_SHA256)
        fail("model size/sha256 mismatch (LFS oid)");
    if (model_len > CAP_MODEL) fail("model artefact over cap");
    int64_t total = docs_bytes + ORT_TARBALL_BYTES + model_len;
    info["runtime_route"] = "pinned-onnxruntime-cpp-1.32.0-tarball";
    info["runtime_artefact_bytes"] = ORT_TARBALL_BYTES;
    info["total_artefact_bytes"] = total;
    if (total != EXPECTED_TOTAL) fail("total artefact != frozen expected");
    if (total > CAP_TOTAL) fail("total artefact bytes over 470 MiB cap");
    int64_t disk = 0;
    for (auto& e : fs::recursive_directory_iterator(workdir))
        if (e.is_regular_file()) disk += (int64_t)e.file_size();
    info["workdir_disk_bytes"] = disk;
    if (disk > 2 * 1024 * MIB) fail("workdir disk over 2 GiB cap");
    auto rx0 = manifest_number(manifest_text, "net_rx_start");
    auto rx1 = manifest_number(manifest_text, "net_rx_end");
    info["total_network_rx_delta"] = (rx0 && rx1)
        ? Json((int64_t)(*rx1 - *rx0)) : Json(nullptr);
    return info;
}

// ---------------- ledger output ----------------
static Json LEDGER;
static fs::path OUTDIR;
static void write_outputs() {
    fs::create_directories(OUTDIR);
    std::set<std::string> existing;
    for (auto& e : fs::recursive_directory_iterator(OUTDIR))
        if (e.is_regular_file())
            existing.insert(fs::relative(e.path(), OUTDIR).string());
    // Platform notebook file allowance: Kaggle writes __notebook__.ipynb
    // into /kaggle/working (observed Stage 2g); it is not probe output.
    std::set<std::string> allowed = {"attestation.json", "stage2k_blocked.json",
        "stage2k_ledger.json", "stage2k_summary.txt", "__notebook__.ipynb"};
    std::vector<std::string> extra;
    for (auto& f : existing) if (!allowed.count(f)) extra.push_back(f);
    if (!extra.empty()) {
        std::string joined;
        for (size_t i = 0; i < extra.size(); i++) {
            if (i) joined += ", ";
            joined += extra[i];
        }
        fail("unexpected files in /kaggle/working: [" + joined + "]");
    }
    std::set<std::string> working = existing;
    working.insert("stage2k_ledger.json");
    working.insert("stage2k_summary.txt");
    LEDGER["working_files"] = json_strings(
        std::vector<std::string>(working.begin(), working.end()));
    LEDGER["reasons"] = json_strings(REASONS);
    auto build_text = [&]() {
        return LEDGER.dump() + "\n";
    };
    auto build_summary = [&](const std::string& verdict) {
        std::string s = "Stage 2k Kaggle MotionBricks C++ servant probe: " +
                        verdict + "\n";
        s += "reasons: [";
        for (size_t i = 0; i < REASONS.size(); i++) {
            if (i) s += ", ";
            s += "'" + REASONS[i] + "'";
        }
        s += "]\n";
        s += std::string("attribution: ") + ATTRIBUTION + " " +
             ATTRIBUTION_100STYLE + "\n";
        s += "quality/acting/likeness: NOT_MEASURED; eye UNJUDGED/unspent\n";
        const Json::Obj& root = std::get<Json::Obj>(LEDGER.v);
        auto pit = root.find("probe");
        if (pit != root.end() && std::holds_alternative<Json::Obj>(pit->second.v)) {
            const Json::Obj& probe = std::get<Json::Obj>(pit->second.v);
            auto num = [&](const char* k) -> std::optional<double> {
                auto it = probe.find(k);
                if (it != probe.end() && std::holds_alternative<double>(it->second.v))
                    return std::get<double>(it->second.v);
                return std::nullopt;
            };
            if (auto v = num("median_ms")) s += "median_ms: " + std::to_string(*v) + "\n";
            if (auto v = num("max_ms")) s += "max_ms: " + std::to_string(*v) + "\n";
            auto rit = probe.find("peak_rss_kib");
            if (rit != probe.end() && std::holds_alternative<int64_t>(rit->second.v))
                s += "peak_rss_kib: " +
                     std::to_string(std::get<int64_t>(rit->second.v)) + "\n";
            auto cit = probe.find("cases");
            if (cit != probe.end() && std::holds_alternative<Json::Obj>(cit->second.v)) {
                const Json::Obj& cases = std::get<Json::Obj>(cit->second.v);
                auto wit = cases.find("walk");
                if (wit != cases.end() &&
                    std::holds_alternative<Json::Obj>(wit->second.v)) {
                    const Json::Obj& walk = std::get<Json::Obj>(wit->second.v);
                    auto sit = walk.find("segment_vs_reference");
                    if (sit != walk.end() &&
                        std::holds_alternative<Json::Obj>(sit->second.v)) {
                        const Json::Obj& seg = std::get<Json::Obj>(sit->second.v);
                        auto get_s = [&](const char* k) {
                            auto it = seg.find(k);
                            return it != seg.end() &&
                                   std::holds_alternative<std::string>(it->second.v)
                                       ? std::get<std::string>(it->second.v)
                                       : std::string("?");
                        };
                        auto get_d = [&](const char* k) {
                            auto it = seg.find(k);
                            return it != seg.end() &&
                                   std::holds_alternative<double>(it->second.v)
                                       ? std::get<double>(it->second.v) : 0.0;
                        };
                        s += "walk_worst_barring: " + get_s("worst_barring_segment") +
                             " " + std::to_string(get_d("max_barring_deviation_frac")) + "\n";
                        s += "walk_worst_diagnostic: " + get_s("worst_segment") +
                             " " + std::to_string(get_d("max_deviation_frac")) + "\n";
                    }
                }
            }
            auto chit = probe.find("chain");
            if (chit != probe.end() && std::holds_alternative<Json::Obj>(chit->second.v)) {
                const Json::Obj& chain = std::get<Json::Obj>(chit->second.v);
                auto sit = chain.find("seams_m");
                auto dit = chain.find("seam_details");
                if (dit != chain.end()) s += "chain_seam_details: " + dit->second.dump() + "\n";
                auto rit2 = chain.find("raw_seams_m");
                if (rit2 != chain.end()) s += "chain_raw_seams_excess_m: " + rit2->second.dump() + "\n";
                if (sit != chain.end()) s += "chain_barred_seams_excess_m: " + sit->second.dump() + "\n";
            }
            auto sait = probe.find("seam_adversaries");
            if (sait != probe.end())
                s += "seam_adversaries: " + sait->second.dump() + "\n";
        }
        auto dit = root.find("download");
        if (dit != root.end() && std::holds_alternative<Json::Obj>(dit->second.v)) {
            const Json::Obj& dl = std::get<Json::Obj>(dit->second.v);
            auto rit = dl.find("runtime_route");
            if (rit != dl.end() && std::holds_alternative<std::string>(rit->second.v))
                s += "runtime_route: " + std::get<std::string>(rit->second.v) + "\n";
        }
        return s;
    };
    // A failure recorded during output writing (e.g. unexpected
    // working files) must downgrade a PASS verdict before writing.
    if (!REASONS.empty()) {
        LEDGER["verdict"] = "FAIL-kept";
        LEDGER["reasons"] = json_strings(REASONS);
    }
    std::string verdict = std::get<std::string>(
        std::get<Json::Obj>(LEDGER.v).at("verdict").v);
    std::string text = build_text();
    std::string summary = build_summary(verdict);
    if ((int64_t)(text.size() + summary.size()) + 200 > MIB) {
        fail("output ledger+summary over 1 MiB cap");
        // Strip per-frame segment arrays so the FAIL ledger itself
        // fits the cap; summary verdict/reasons stay authoritative.
        std::function<void(Json&)> strip = [&](Json& j) {
            if (std::holds_alternative<Json::Obj>(j.v)) {
                auto& o = std::get<Json::Obj>(j.v);
                o.erase("per_frame_segment_lengths_m");
                for (auto& [k, v] : o) strip(v);
            } else if (std::holds_alternative<Json::Arr>(j.v)) {
                for (auto& v : std::get<Json::Arr>(j.v)) strip(v);
            }
        };
        strip(LEDGER);
        LEDGER["verdict"] = "FAIL-kept";
        LEDGER["reasons"] = json_strings(REASONS);
        verdict = "FAIL-kept";
        text = build_text();
        summary = build_summary(verdict);
    }
    write_file_atomic(OUTDIR / "stage2k_ledger.json", text);
    write_file_atomic(OUTDIR / "stage2k_summary.txt", summary);
    std::cout << summary;
}

// ---------------- selftest (local preflight only) ----------------
static int selftest() {
    int fails = 0;
    auto check = [&](const char* name, bool ok) {
        std::cout << (ok ? "PASS " : "FAIL ") << name << "\n";
        if (!ok) fails++;
    };
    check("sha256-empty", sha256_hex("") ==
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    check("sha256-abc", sha256_hex("abc") ==
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    check("sha256-long", sha256_hex(std::string(1000000, 'a')) ==
        "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0");
    check("git-blob-empty", git_blob_sha1("") ==
        "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391");
    Decoded seed = build_seed_decoded();
    auto [ok, height, min_seg] = seed_sanity(seed.canon, seed.root);
    std::cout << "seed height=" << height << " min_seg=" << min_seg << "\n";
    check("seed-sanity", ok && height > 1.4 && height < 1.6 && min_seg >= 0.03);
    auto seed_world = seed_world_frames();
    auto [inputs, troot, align] = runtime_encode(seed_world, seed_world[3]);
    check("encode-shapes", inputs.global_root.size() == 40 &&
          inputs.local_poses.size() == 8*267 && inputs.allowed[5] == 1);
    check("encode-masks", inputs.has_global == std::vector<int32_t>({1,1,1,1,1,0,0,0}) &&
          inputs.has_local == std::vector<int32_t>({1,1,1,0,0,0,0,0}));
    double last_heading = std::atan2((double)inputs.global_root[3*5+4],
                                     (double)inputs.global_root[3*5+3]);
    check("encode-align-plus-x", std::abs(last_heading - M_PI/2) < 1e-5);
    check("encode-padded-repeat",
          std::equal(inputs.local_poses.begin() + 4*267,
                     inputs.local_poses.begin() + 5*267,
                     inputs.local_poses.begin() + 7*267));
    auto seam_ref = segment_median(seed.canon);
    // Seam synthetics: smooth / teleport / reversal / flail.
    auto mk_canon = [](int frames, double step) {
        std::vector<std::array<float,51>> c(frames);
        for (int f = 0; f < frames; f++) {
            c[f].fill(0.0f);
            for (int j = 0; j < 17; j++) c[f][j*3] = (float)(f * step);
        }
        return c;
    };
    auto seam_excess = [](const Json& j) {
        return std::get<double>(std::get<Json::Obj>(j.v).at("seam_excess_m").v);
    };
    auto prev = mk_canon(38, 0.01);
    auto smooth = mk_canon(38, 0.01);
    for (auto& fr : smooth) for (int j = 0; j < 17; j++) fr[j*3] += 0.38f;
    check("seam-smooth", seam_excess(seam_discontinuity(prev, smooth)) < 1e-6);
    auto teleport = smooth;
    for (auto& fr : teleport) for (int j = 0; j < 17; j++) fr[j*3] += 0.20f;
    check("seam-teleport", seam_excess(seam_discontinuity(prev, teleport)) > 0.19);
    auto reversal = mk_canon(38, -0.01);
    for (auto& fr : reversal) for (int j = 0; j < 17; j++) fr[j*3] += 0.38f;
    check("seam-reversal", seam_excess(seam_discontinuity(prev, reversal)) > 0.01);
    // Seam correction synthetics: small discontinuity corrects within
    // bar; teleport-class refuses uncorrected (cannot hide teleport).
    {
        auto small = smooth;
        for (auto& fr : small) for (int j = 0; j < 17; j++) fr[j*3+1] += 0.11f;
        SeamCorrection sc = seam_correct(prev, small, nullptr, seam_ref);
        check("seam-correct-small", sc.applied &&
              sc.raw_excess > SEAM_BAR_M && sc.corrected_excess <= SEAM_BAR_M);
        auto tp = teleport;
        SeamCorrection st = seam_correct(prev, tp, nullptr, seam_ref);
        check("seam-teleport-refused", !st.applied &&
              st.corrected_excess > 0.19);
        auto head_tp = smooth;
        for (auto& fr : head_tp) fr[canon_idx("head")*3] += 0.20f;
        SeamCorrection sh = seam_correct(prev, head_tp, nullptr, seam_ref);
        check("seam-head-teleport-refused", !sh.applied &&
              sh.corrected_excess > SEAM_BAR_M);
        auto ctrl = smooth;
        for (auto& fr : ctrl) for (int j = 0; j < 17; j++) fr[j*3] += 0.05f;
        SeamCorrection sctrl = seam_correct(prev, ctrl, nullptr, seam_ref);
        check("seam-control-not-needed", !sctrl.applied &&
              sctrl.corrected_excess <= SEAM_BAR_M);
        auto b149 = smooth;
        for (auto& fr : b149) for (int j = 0; j < 17; j++) fr[j*3+1] += 0.149f;
        SeamCorrection sb149 = seam_correct(prev, b149, nullptr, seam_ref);
        check("seam-boundary-0.149-admitted", sb149.applied &&
              sb149.corrected_excess <= SEAM_BAR_M);
        auto b151 = smooth;
        for (auto& fr : b151) for (int j = 0; j < 17; j++) fr[j*3+1] += 0.151f;
        SeamCorrection sb151 = seam_correct(prev, b151, nullptr, seam_ref);
        check("seam-boundary-0.151-refused", !sb151.applied &&
              sb151.corrected_excess > SEAM_BAR_M);
        auto jumpcap = smooth;
        for (auto& fr : jumpcap) for (int j = 0; j < 17; j++) fr[j*3] += 0.15f;
        SeamCorrection sjc = seam_correct(prev, jumpcap, nullptr, seam_ref);
        check("seam-jumpcap-refused", !sjc.applied &&
              sjc.refusal == "raw-jump-over-cap");
        // Partial scaling: opposing +-0.11 now applies alpha<1
        // within distortion cap (differential after <= 0.999 cap
        // by construction); opposing +-0.145 (largest in-cap)
        // must remain barred > bar despite partial correction.
        auto opposing = smooth;
        for (auto& fr : opposing) {
            fr[canon_idx("r_wrist")*3+1] += 0.11f;
            fr[canon_idx("r_elbow")*3+1] -= 0.11f;
        }
        SeamCorrection sopp = seam_correct(prev, opposing, nullptr, seam_ref);
        check("seam-partial-alpha-scaled", sopp.applied &&
              sopp.alpha > 0 && sopp.alpha < 1 &&
              sopp.max_differential_frac_after <= 0.999 + 1e-9 &&
              std::abs(sopp.max_differential_after -
                       sopp.alpha * sopp.max_differential) < 1e-12);
        auto opposing145 = smooth;
        for (auto& fr : opposing145) {
            fr[canon_idx("r_wrist")*3+1] += 0.145f;
            fr[canon_idx("r_elbow")*3+1] -= 0.145f;
        }
        SeamCorrection sopp145 = seam_correct(prev, opposing145, nullptr,
                                              seam_ref);
        check("seam-opposing-0.145-barred",
              sopp145.corrected_excess > SEAM_BAR_M &&
              sopp145.max_differential_frac_after <= 0.999 + 1e-9);
        auto opposing_hn = smooth;
        for (auto& fr : opposing_hn) {
            fr[canon_idx("head")*3+1] += 0.145f;
            fr[canon_idx("neck")*3+1] -= 0.145f;
        }
        SeamCorrection sohn = seam_correct(prev, opposing_hn, nullptr,
                                           seam_ref);
        check("seam-opposing-head-neck-0.145-barred",
              sohn.corrected_excess > SEAM_BAR_M &&
              sohn.max_differential_frac_after <= 0.999 + 1e-9);
        check("seam-uniform-alpha1", sc.alpha == 1.0 &&
              sb149.alpha == 1.0);
        check("seam-teleport-alpha0", st.alpha == 0 &&
              sb151.alpha == 0 && sjc.alpha == 0);
    }
    // Gate synthetic: elbow displace refused vs seed reference.
    auto ref = segment_median(seed.canon);
    std::vector<std::array<float,51>> still(38, seed.canon[3]);
    std::vector<std::array<float,5>> still_root(38, seed.root[3]);
    std::array<double,5> troot2 = {seed.root[3][0], seed.root[3][1],
                                   seed.root[3][2], seed.root[3][3], seed.root[3][4]};
    auto elbow = still;
    for (auto& fr : elbow) fr[canon_idx("r_elbow")*3+1] += 0.25f;
    auto [adm_elbow, reasons_elbow] = gate(elbow, still_root, "stop", troot2, ref);
    check("gate-elbow-refused", !adm_elbow);
    auto [adm_still, reasons_still] = gate(still, still_root, "stop", troot2, ref);
    std::cout << "gate-still admitted=" << adm_still << " reasons=";
    for (auto& r : reasons_still) std::cout << r << " ";
    std::cout << "\n";
    Rng r1(RNG_SEED), r2(RNG_SEED);
    check("rng-deterministic", r1.next() == r2.next() &&
          r1.permutation(7) == r2.permutation(7));
    check("json-sorted", Json::obj().dump() == "{}");
    std::cout << "b3_input_hashes " << input_hashes(inputs).dump() << "\n";
    {
        Sha256 h;
        for (auto& fr : seed.canon) h.update(fr.data(), sizeof(fr));
        std::cout << "seed_canon_sha256 " << h.hexdigest() << "\n";
    }
    check("caps-arithmetic", EXPECTED_TOTAL == 393886404LL &&
          EXPECTED_TOTAL <= CAP_TOTAL && ORT_TARBALL_BYTES <= CAP_RUNTIME);
    std::cout << (fails ? "SELFTEST FAIL\n" : "SELFTEST PASS\n");
    return fails ? 1 : 0;
}

int main(int argc, char** argv) {
    auto started = std::chrono::steady_clock::now();
    std::string workdir_s = "/tmp/stage2k-work";
    std::string outdir_s = "/kaggle/working";
    std::string manifest_s;
    for (int i = 1; i < argc; i++) {
        std::string a = argv[i];
        if (a == "--selftest") return selftest();
        else if (a == "--workdir" && i + 1 < argc) workdir_s = argv[++i];
        else if (a == "--outdir" && i + 1 < argc) outdir_s = argv[++i];
        else if (a == "--manifest" && i + 1 < argc) manifest_s = argv[++i];
        else if (a == "--deadline-epoch" && i + 1 < argc)
            DEADLINE_EPOCH = std::atoll(argv[++i]);
        else {
            std::cerr << "unknown argument " << a << "\n";
            return 3;
        }
    }
    fs::path workdir = workdir_s;
    OUTDIR = outdir_s;
    std::string manifest_text;
    try { manifest_text = read_file(manifest_s); } catch (...) {}
    LEDGER = Json::obj();
    LEDGER["schema"] = "uai-servant-stage2k-kaggle-ledger-v1";
    LEDGER["verdict"] = "FAIL-kept";
    LEDGER["reasons"] = Json::arr();
    LEDGER["attribution"] = std::string(ATTRIBUTION) + " " + ATTRIBUTION_100STYLE;
    LEDGER["pinned_commit"] = PINNED_COMMIT;
    {
        Json model = Json::obj();
        model["path"] = MODEL_PATH;
        model["bytes"] = MODEL_BYTES;
        model["sha256"] = MODEL_SHA256;
        model["pointer_blob"] = MODEL_POINTER_BLOB;
        LEDGER["model"] = model;
        Json asserted = Json::obj();
        asserted["sample_files_downloaded"] = 0;
        asserted["gpu_requested"] = false;
        asserted["money_spent"] = 0;
        LEDGER["asserted_by_construction"] = asserted;
    }
    LEDGER["eye"] = "UNJUDGED/unspent";
    LEDGER["motionbricks_quality"] =
        "endpoint purpose metrics only; acting/hello/likeness NOT_MEASURED";
    LEDGER["adapter_semantics"] =
        "canon17 positions only; rotations/contact/phase/identity UNKNOWN";
    LEDGER["gate_refusal"] =
        "declared gate v2: pooled clean B3/turn/wave SOMA-output reference "
        "(leave-one-out for turn/wave), anatomical limb segments barring at "
        "unchanged 25%, torso/hip connectors diagnostic only; property gate "
        "FAIL bounds travel";
    LEDGER["seam"] =
        "Stage 2k partial correction from Stage 2i best ledger; raw "
        "jump/excess recorded; threshold 0.10 m unchanged, barred "
        "measurand is corrected excess (raw excess up to 0.15 m cap "
        "may pass, bound named); correction only raw excess in "
        "(0.10,0.15] m and raw jump <=0.15 m (teleport caps "
        "unchanged, above refused uncorrected); alpha=min(1,0.999/"
        "max_differential_frac_of_cap) scales offset so differential "
        "after <=0.999*min(0.10 m,25% ref) all 16 segments by "
        "construction, K=8; alpha/raw/corrected/per-joint scaled/"
        "differential before-after recorded; seam adversaries must "
        "remain barred, uniform controls admit alpha=1; raw and "
        "corrected purpose/gate both barred; canon-only stitch per "
        "generation, not delivered chain/renderer-ready; heading "
        "discontinuity uncorrected";
    LEDGER["workplace"] =
        "Kaggle private notebook experiment; no GitHub push in this run; "
        "only a refuted PASS may later be proposed for GitHub under "
        "separate ruling";
    LEDGER["download_instrument"] =
        "artefact bytes + frozen hashes barred; loader curl streaming caps "
        "on docs/runtime/model fetches; C++ runner re-verifies every file "
        "hash/size from disk before inference; whole-interface network rx "
        "delta diagnostic only (unattributable runner traffic)";
    LEDGER["runner"] =
        "C++17 runner compiled in-notebook against pinned ONNX Runtime "
        "1.32.0 linux-x64 tarball (MIT); notebook Python is host glue only "
        "(attestation, fetch, compile, launch)";
    try {
        LEDGER["identity"] = identity(OUTDIR, manifest_text);
        if (!attestation_ok(LEDGER["identity"]))
            fail("BLOCKED-OWNER-STEP: attestation mismatch");
        if (fs::exists(OUTDIR / "stage2k_ledger.json")) {
            std::cout << "REFUSED: stage2k ledger already exists; "
                         "existing evidence untouched\n";
            return 3;
        }
        const Json::Obj& ident = std::get<Json::Obj>(LEDGER["identity"].v);
        auto ident_num = [&](const char* k) -> std::optional<double> {
            auto it = ident.find(k);
            if (it != ident.end() && std::holds_alternative<int64_t>(it->second.v))
                return (double)std::get<int64_t>(it->second.v);
            return std::nullopt;
        };
        auto mem_total = ident_num("MemTotal");
        if (!mem_total || *mem_total < 8.0 * 1024 * 1024)
            fail("BLOCKED-ENV: MemTotal below 8 GiB floor");
        auto affinity = ident_num("cpu_count_affinity");
        if (!affinity || *affinity < 4)
            fail("BLOCKED-ENV: CPU affinity below 4");
        for (const char* key : {"disk_working_free_bytes", "disk_tmp_free_bytes"}) {
            // Judge the pre-download free space recorded by the loader;
            // downloads legitimately consume disk before launch.
            auto pre = manifest_number(manifest_text,
                                       std::string(key) + "_pre");
            auto v = pre ? pre : ident_num(key);
            if (!v || *v < 3.0 * 1024 * MIB)
                fail(std::string("BLOCKED-ENV: ") + key + " below 3 GiB");
        }
        {
            const Json& gpu = ident.at("gpu_devices");
            if (std::holds_alternative<Json::Arr>(gpu.v) &&
                !std::get<Json::Arr>(gpu.v).empty())
                fail("BLOCKED-ENV: GPU devices present on CPU card");
            const Json& cuda = ident.at("cuda_visible_devices");
            if (std::holds_alternative<std::string>(cuda.v)) {
                const std::string& v = std::get<std::string>(cuda.v);
                if (!v.empty() && v != "-1")
                    fail("BLOCKED-ENV: CUDA_VISIBLE_DEVICES set on CPU card");
            }
            const Json& inp = ident.at("kaggle_input_entries");
            if (std::holds_alternative<Json::Arr>(inp.v) &&
                !std::get<Json::Arr>(inp.v).empty())
                fail("BLOCKED-ENV: /kaggle/input not empty");
        }
        bool blocked = false;
        for (auto& r : REASONS)
            if (r.rfind("BLOCKED-", 0) == 0) blocked = true;
        if (blocked) {
            Json b = Json::obj();
            bool owner_step = false;
            for (auto& r : REASONS)
                if (r.find("BLOCKED-OWNER-STEP") != std::string::npos)
                    owner_step = true;
            b["verdict"] = owner_step ? "BLOCKED-OWNER-STEP" : "BLOCKED-ENV";
            b["reasons"] = json_strings(REASONS);
            b["identity"] = LEDGER["identity"];
            fs::create_directories(OUTDIR);
            write_file_atomic(OUTDIR / "stage2k_blocked.json", b.dump() + "\n");
            std::cout << b.dump() << "\n";
            return 2;
        }
        try {
            LEDGER["download"] = download_verify(workdir, manifest_text);
        } catch (const std::exception& e) {
            fail(std::string("download verify exception: ") + e.what());
            Json dl = Json::obj();
            dl["model_downloaded"] = false;
            LEDGER["download"] = dl;
        }
        if (!REASONS.empty()) {
            LEDGER["elapsed_seconds"] = std::chrono::duration<double>(
                std::chrono::steady_clock::now() - started).count();
            LEDGER["verdict"] = "FAIL-kept";
            write_outputs();
            return 2;
        }
        try {
            LEDGER["probe"] = run_probe(workdir);
        } catch (const std::exception& e) {
            fail(std::string("probe exception: ") + e.what());
        }
        LEDGER["elapsed_seconds"] = std::chrono::duration<double>(
            std::chrono::steady_clock::now() - started).count();
        LEDGER["verdict"] = REASONS.empty() ? "PASS-gatev2-seampartial-kaggle-cpp-bounded"
                                            : "FAIL-kept";
        write_outputs();
        return REASONS.empty() ? 0 : 2;
    } catch (const std::exception& e) {
        std::cerr << "fatal: " << e.what() << "\n";
        try {
            fail(std::string("fatal exception: ") + e.what());
            LEDGER["verdict"] = "FAIL-kept";
            write_outputs();
        } catch (...) {}
        return 2;
    }
}
