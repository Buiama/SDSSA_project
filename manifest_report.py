import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ANDROID_NS = "{http://schemas.android.com/apk/res/android}"

PERMISSION_CATEGORIES = {
    "location":        {"ACCESS_FINE_LOCATION", "ACCESS_COARSE_LOCATION", "ACCESS_BACKGROUND_LOCATION"},
    "sms_mms":         {"READ_SMS", "RECEIVE_SMS", "SEND_SMS", "WRITE_SMS", "RECEIVE_MMS", "RECEIVE_WAP_PUSH"},
    "calls_phone":     {"READ_CALL_LOG", "WRITE_CALL_LOG", "PROCESS_OUTGOING_CALLS", "READ_PHONE_STATE",
                        "READ_PHONE_NUMBERS", "CALL_PHONE", "ANSWER_PHONE_CALLS"},
    "contacts_accounts": {"READ_CONTACTS", "WRITE_CONTACTS", "GET_ACCOUNTS"},
    "calendar":        {"READ_CALENDAR", "WRITE_CALENDAR"},
    "microphone":      {"RECORD_AUDIO"},
    "camera":          {"CAMERA"},
    "storage_media":   {"READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE", "MANAGE_EXTERNAL_STORAGE",
                        "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO", "READ_MEDIA_AUDIO"},
    "network":         {"INTERNET", "ACCESS_NETWORK_STATE", "ACCESS_WIFI_STATE", "CHANGE_WIFI_STATE"},
    "persistence_background": {"RECEIVE_BOOT_COMPLETED", "WAKE_LOCK", "FOREGROUND_SERVICE",
                               "REQUEST_IGNORE_BATTERY_OPTIMIZATIONS", "SCHEDULE_EXACT_ALARM"},
    "privileged_control": {"BIND_ACCESSIBILITY_SERVICE", "BIND_DEVICE_ADMIN", "SYSTEM_ALERT_WINDOW",
                           "PACKAGE_USAGE_STATS", "BIND_NOTIFICATION_LISTENER_SERVICE",
                           "REQUEST_INSTALL_PACKAGES", "QUERY_ALL_PACKAGES", "READ_LOGS", "DISABLE_KEYGUARD"},
}

BOOT_ACTIONS = {"android.intent.action.BOOT_COMPLETED", "android.intent.action.QUICKBOOT_POWERON",
                "android.intent.action.LOCKED_BOOT_COMPLETED"}


def categorize_permissions(perms):
    out = {}
    for cat, names in PERMISSION_CATEGORIES.items():
        hit = sorted(p for p in perms
                     if p.startswith(("android.permission.", "com.android.")) and p.rsplit(".", 1)[-1] in names)
        if hit:
            out[cat] = hit
    return out


def _attr(el, name):
    return el.get(ANDROID_NS + name)


def _resolve(package, name):
    if not name:
        return name
    if name.startswith("."):
        return package + name
    if "." not in name:
        return package + "." + name
    return name


def analyze_manifest(root):
    package = root.get("package") or ""
    app = root.find("application")
    comps = {"activity": [], "service": [], "receiver": [], "provider": []}
    if app is not None:
        for tag in comps:
            tags = [tag, "activity-alias"] if tag == "activity" else [tag]
            for t in tags:
                for el in app.iter(t):
                    filters = [{"actions": [_attr(a, "name") for a in f.findall("action")],
                                "categories": [_attr(c, "name") for c in f.findall("category")]}
                               for f in el.findall("intent-filter")]
                    comps[tag].append({
                        "name": _resolve(package, _attr(el, "name")),
                        "exported": _attr(el, "exported"),
                        "enabled": _attr(el, "enabled"),
                        "permission": _attr(el, "permission"),
                        "filters": filters,
                    })
    return package, comps


def effectively_exported(c):
    if c["exported"] == "true":
        return True
    if c["exported"] == "false":
        return False
    return bool(c["filters"])


def uncategorized_platform_permissions(perms):
    known = set().union(*PERMISSION_CATEGORIES.values())
    return sorted(p for p in perms
                  if p.startswith(("android.permission.", "com.android.")) and p.rsplit(".", 1)[-1] not in known)


def derive_indicators(comps, perms):
    def receiver_has(actions):
        return any(a in actions for c in comps["receiver"] for f in c["filters"] for a in f["actions"])

    def with_permission(kind, perm):
        return [c["name"] for c in comps[kind] if c["permission"] == perm]

    launcher = any("android.intent.action.MAIN" in f["actions"] and
                   any(cat in ("android.intent.category.LAUNCHER", "android.intent.category.LEANBACK_LAUNCHER")
                       for cat in f["categories"])
                   for c in comps["activity"] for f in c["filters"])
    return {
        "has_launcher_activity": launcher,                       # False = no icon in the launcher
        "boot_receiver": receiver_has(BOOT_ACTIONS),
        "sms_received_receiver": receiver_has({"android.provider.Telephony.SMS_RECEIVED"}),
        "call_state_or_outgoing_receiver": receiver_has({"android.intent.action.PHONE_STATE",
                                                         "android.intent.action.NEW_OUTGOING_CALL"}),
        "accessibility_service": with_permission("service", "android.permission.BIND_ACCESSIBILITY_SERVICE"),
        "notification_listener": with_permission("service", "android.permission.BIND_NOTIFICATION_LISTENER_SERVICE"),
        "device_admin_receiver": with_permission("receiver", "android.permission.BIND_DEVICE_ADMIN"),
        "overlay_permission": "android.permission.SYSTEM_ALERT_WINDOW" in perms,
        "exported_components_explicit": sum(1 for k in comps for c in comps[k] if c["exported"] == "true"),
        "exported_components": sum(1 for k in comps for c in comps[k] if effectively_exported(c)),
    }


def file_info(path):
    data = Path(path).read_bytes()
    return {"file": Path(path).name, "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "md5": hashlib.md5(data).hexdigest()}


def archive_structure(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    return {
        "dex_files": sorted(n for n in names if re.fullmatch(r"classes\d*\.dex", n)),
        "native_abis": sorted({n.split("/")[1] for n in names if n.startswith("lib/") and n.count("/") >= 2}),
        "native_lib_count": sum(1 for n in names if n.startswith("lib/") and n.endswith(".so")),
        "entry_count": len(names),
    }


def _safe(fn, default=None):
    try:
        return fn()
    except Exception: 
        return default


def build_report(path):
    try:
        from androguard.core.apk import APK                      
    except ImportError:
        from androguard.core.bytecodes.apk import APK            
    apk = APK(str(path))
    root = apk.get_android_manifest_xml()
    package, comps = analyze_manifest(root)
    perms = sorted(_safe(apk.get_permissions, []))
    certs = []
    for c in _safe(apk.get_certificates, []) or []:
        certs.append({"subject": _safe(lambda: c.subject.human_friendly),
                      "issuer": _safe(lambda: c.issuer.human_friendly),
                      "sha256": _safe(lambda: c.sha256_fingerprint.replace(" ", ""))})
    report = file_info(path)
    report.update({
        "package": package or _safe(apk.get_package),
        "app_name": _safe(apk.get_app_name),
        "version_name": _safe(apk.get_androidversion_name),
        "version_code": _safe(apk.get_androidversion_code),
        "min_sdk": _safe(apk.get_min_sdk_version),
        "target_sdk": _safe(apk.get_target_sdk_version),
        "signing": {"v1": _safe(apk.is_signed_v1), "v2": _safe(apk.is_signed_v2),
                    "v3": _safe(apk.is_signed_v3), "certificates": certs},
        "archive": archive_structure(path),
        "permissions": perms,
        "permission_categories": categorize_permissions(perms),
        "uncategorized_platform_permissions": uncategorized_platform_permissions(perms),
        "components": comps,
        "indicators": derive_indicators(comps, perms),
    })
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("apks", nargs="+", help="APK files")
    ap.add_argument("-o", "--out", default="out", help="output directory (default: out)")
    args = ap.parse_args()
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    for apk_path in args.apks:
        try:
            rep = build_report(apk_path)
        except Exception as e:
            print(f"[!] {apk_path}: {e}", file=sys.stderr)
            continue
        target = outdir / (Path(apk_path).stem + ".json")
        target.write_text(json.dumps(rep, indent=2, ensure_ascii=False))
        print(f"[+] {apk_path}: package={rep['package']} permissions={len(rep['permissions'])} -> {target}")


if __name__ == "__main__":
    main()
