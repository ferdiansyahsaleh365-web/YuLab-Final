# tools_api.py
# Penghubung ke layanan luar lewat API key: VirusTotal dan WHOIS (WhoisXML API).
# Hanya memakai library bawaan Python (urllib), jadi tidak perlu install apa pun.
#
# Keamanan:
#  - API key milik pengguna sendiri. Tidak ditulis ke file dan tidak pernah dicatat di log.
#  - Alamat layanan dikunci (tidak bisa diubah oleh input pengguna).
#  - Input divalidasi (panjang dan format) sebelum dikirim.
#  - Semua kegagalan jaringan diubah jadi pesan yang jelas, tanpa membocorkan key.

import base64
import ipaddress
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

VT_BASE = "https://www.virustotal.com/api/v3"
WHOIS_URL = "https://www.whoisxmlapi.com/whoisserver/WhoisService"
TIMEOUT = 12


class ApiError(Exception):
    """Kesalahan yang aman ditampilkan ke pengguna."""


def kunci_valid(kunci):
    return bool(re.fullmatch(r"[A-Za-z0-9_\-]{16,128}", kunci or ""))


def _minta(url, header=None, data=None):
    """Kirim permintaan, kembalikan (kode_http, json)."""
    req = urllib.request.Request(url, headers=header or {}, data=data)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, json.loads(r.read(2_000_000).decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        try:
            isi = json.loads(e.read(100_000).decode("utf-8", "replace"))
        except ValueError:
            isi = {}
        return e.code, isi
    except urllib.error.URLError as e:
        raise ApiError(f"Tidak bisa terhubung ke layanan. Cek koneksi internet. ({type(e.reason).__name__})")
    except OSError:
        raise ApiError("Koneksi ke layanan terlalu lama (timeout). Coba lagi.")
    except ValueError:
        raise ApiError("Balasan layanan tidak bisa dibaca.")


# ---------------- VirusTotal ----------------

def jenis_target(teks):
    """Tentukan jenis input: file (hash), ip, url, atau domain."""
    t = (teks or "").strip()
    if not t:
        raise ApiError("Isi dulu URL, domain, IP, atau hash.")
    if len(t) > 2048:
        raise ApiError("Input terlalu panjang (maksimal 2048 karakter).")
    if re.fullmatch(r"[a-fA-F0-9]{32}|[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", t):
        return "file", t.lower()
    try:
        return "ip", str(ipaddress.ip_address(t))
    except ValueError:
        pass
    if "://" in t or "/" in t or "?" in t:
        return "url", (t if "://" in t else "http://" + t)
    d = t.lower().rstrip(".")
    if re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+", d):
        return "domain", d
    raise ApiError("Format tidak dikenali. Gunakan URL, domain, alamat IP, atau hash (MD5/SHA-1/SHA-256).")


def vt_periksa(kunci, teks):
    """Periksa target di VirusTotal. Mengembalikan dict hasil untuk ditampilkan."""
    if not kunci_valid(kunci):
        raise ApiError("API key VirusTotal belum diisi atau formatnya tidak valid.")
    jenis, target = jenis_target(teks)
    header = {"x-apikey": kunci, "accept": "application/json"}
    if jenis == "file":
        endpoint, gui = f"/files/{target}", "file"
    elif jenis == "ip":
        endpoint, gui = f"/ip_addresses/{target}", "ip-address"
    elif jenis == "domain":
        endpoint, gui = f"/domains/{target}", "domain"
    else:
        uid = base64.urlsafe_b64encode(target.encode()).decode().rstrip("=")
        endpoint, gui = f"/urls/{uid}", "url"

    kode, isi = _minta(VT_BASE + endpoint, header)

    if kode == 404 and jenis == "url":
        # URL belum pernah dipindai: kirim untuk dianalisis
        h2 = dict(header, **{"content-type": "application/x-www-form-urlencoded"})
        k2, _ = _minta(VT_BASE + "/urls", h2, urllib.parse.urlencode({"url": target}).encode())
        if k2 == 200:
            return {"jenis": jenis, "target": target, "dikirim": True, "ditemukan": False}
        kode = k2
    if kode in (401, 403):
        raise ApiError("API key VirusTotal ditolak. Periksa kembali key-mu.")
    if kode == 429:
        raise ApiError("Batas permintaan VirusTotal tercapai (akun gratis: sekitar 4 per menit). Tunggu sebentar.")
    if kode == 404:
        return {"jenis": jenis, "target": target, "ditemukan": False, "dikirim": False}
    if kode != 200:
        raise ApiError(f"VirusTotal membalas kode {kode}.")

    d = isi.get("data", {})
    a = d.get("attributes", {})
    stat = a.get("last_analysis_stats", {}) or {}
    mesin = [(n, v.get("category"), v.get("result") or "-")
             for n, v in (a.get("last_analysis_results", {}) or {}).items()
             if v.get("category") in ("malicious", "suspicious")][:15]
    mal, sus = int(stat.get("malicious", 0)), int(stat.get("suspicious", 0))
    level = "TINGGI" if mal >= 3 else "SEDANG" if (mal >= 1 or sus >= 2) else "RENDAH"
    return {
        "jenis": jenis, "target": target, "ditemukan": True, "dikirim": False,
        "stat": {"malicious": mal, "suspicious": sus, "harmless": int(stat.get("harmless", 0)),
                 "undetected": int(stat.get("undetected", 0))},
        "mesin": mesin, "level": level, "reputasi": a.get("reputation"),
        "tautan": f"https://www.virustotal.com/gui/{gui}/{d.get('id', target)}",
    }


# ---------------- WHOIS (WhoisXML API) ----------------

def _tanggal(s):
    """Ubah teks tanggal WHOIS jadi datetime (UTC). Mengembalikan None jika gagal."""
    if not s:
        return None
    s = str(s).strip().replace("Z", "+00:00").replace(" UTC", "+00:00")
    for f in (None, "%Y-%m-%d %H:%M:%S%z", "%Y-%m-%d"):
        try:
            d = datetime.fromisoformat(s) if f is None else datetime.strptime(s, f)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def ambil_domain(teks):
    t = (teks or "").strip().lower()
    if not t:
        raise ApiError("Isi dulu nama domain.")
    if len(t) > 300:
        raise ApiError("Input terlalu panjang.")
    if "://" in t or "/" in t:
        t = urllib.parse.urlparse(t if "://" in t else "http://" + t).hostname or ""
    t = t.rstrip(".")
    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+", t):
        raise ApiError("Format domain tidak valid. Contoh: example.com")
    return t


def whois_periksa(kunci, teks):
    if not kunci_valid(kunci):
        raise ApiError("API key WHOIS belum diisi atau formatnya tidak valid.")
    domain = ambil_domain(teks)
    q = urllib.parse.urlencode({"apiKey": kunci, "domainName": domain, "outputFormat": "JSON"})
    kode, isi = _minta(f"{WHOIS_URL}?{q}")
    if kode in (401, 403):
        raise ApiError("API key WHOIS ditolak atau kuota habis. Periksa akun WhoisXML-mu.")
    if kode == 429:
        raise ApiError("Batas permintaan WHOIS tercapai. Tunggu sebentar.")
    err = isi.get("ErrorMessage")
    if err:
        raise ApiError("Layanan WHOIS menolak permintaan: " + str(err.get("msg", "kesalahan tidak diketahui"))[:120])
    if kode != 200:
        raise ApiError(f"Layanan WHOIS membalas kode {kode}.")
    rec = isi.get("WhoisRecord") or {}
    reg = rec.get("registryData") or {}
    if rec.get("dataError") and not (rec.get("createdDate") or reg.get("createdDate")):
        return {"domain": domain, "ditemukan": False}

    def ambil(k):
        return rec.get(k) or reg.get(k)

    dibuat = _tanggal(ambil("createdDate"))
    umur = None
    if dibuat:
        umur = (datetime.now(timezone.utc) - dibuat).days
    elif isinstance(rec.get("estimatedDomainAge"), int):
        umur = rec["estimatedDomainAge"]
    ns = ((ambil("nameServers") or {}).get("hostNames") or [])[:6]
    reg_org = rec.get("registrant") or {}
    if umur is None:
        level, catatan = "TIDAK DIKETAHUI", "Tanggal pembuatan tidak tersedia."
    elif umur < 30:
        level, catatan = "TINGGI", f"Domain baru dibuat {max(umur, 0)} hari lalu. Situs penipuan sering memakai domain yang sangat baru."
    elif umur < 180:
        level, catatan = "SEDANG", f"Domain berumur {umur} hari (kurang dari 6 bulan). Cocokkan dengan klaim situs."
    else:
        level, catatan = "RENDAH", f"Domain berumur sekitar {umur // 365} tahun {umur % 365 // 30} bulan. Usia saja bukan jaminan aman."
    return {
        "domain": domain, "ditemukan": True, "level": level, "catatan": catatan, "umur": umur,
        "dibuat": str(ambil("createdDate") or "-"), "diubah": str(ambil("updatedDate") or "-"),
        "kedaluwarsa": str(ambil("expiresDate") or "-"), "registrar": str(ambil("registrarName") or "-"),
        "organisasi": str(reg_org.get("organization") or "-"), "negara": str(reg_org.get("country") or "-"),
        "ns": [str(x) for x in ns], "status": str(ambil("status") or "-")[:120],
    }
