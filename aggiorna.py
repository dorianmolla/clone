import requests, os, sys, json

H = {"User-Agent": "Mozilla/5.0"}

def da_url(nome):
    try:
        r = requests.get(os.environ[nome], headers=H, timeout=30)
        r.raise_for_status()
        return r.content.rstrip(b"\n")
    except Exception as e:
        print("Fonte", nome, "non disponibile:", type(e).__name__)
        return None

def da_dropbox(tok, nome):
    try:
        r = requests.post("https://content.dropboxapi.com/2/files/download",
            headers={
                "Authorization": f"Bearer {tok}",
                "Dropbox-API-Arg": json.dumps({"path": os.environ[nome]}),
            }, timeout=30)
        r.raise_for_status()
        return r.content.rstrip(b"\n")
    except Exception as e:
        print("Fonte", nome, "non disponibile:", type(e).__name__)
        return None

try:
    tok = requests.post("https://api.dropbox.com/oauth2/token",
        data={"grant_type": "refresh_token", "refresh_token": os.environ["DBX_REFRESH"]},
        auth=(os.environ["DBX_KEY"], os.environ["DBX_SECRET"]), timeout=30).json()["access_token"]

    parti = [p for p in (da_url("RENTRY_URL"), da_dropbox(tok, "DBX_SRC_PATH")) if p]
    if not parti:
        print("Nessuna fonte disponibile, nessun aggiornamento")
        sys.exit(1)

    contenuto = b"\n".join(parti) + b"\n"

    requests.post("https://content.dropboxapi.com/2/files/upload",
        headers={
            "Authorization": f"Bearer {tok}",
            "Dropbox-API-Arg": '{"path": "/file.txt", "mode": "overwrite"}',
            "Content-Type": "application/octet-stream",
        },
        data=contenuto, timeout=30).raise_for_status()
except SystemExit:
    raise
except Exception as e:
    print("Errore:", type(e).__name__)
    sys.exit(1)
