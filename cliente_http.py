import json
import sys
import urllib.error
import urllib.request


def consultar_rota(base_url, rota):
    url = f"{base_url.rstrip('/')}{rota}"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            corpo = resp.read().decode("utf-8")
            return resp.status, resp.headers.get("Content-Type"), json.loads(corpo)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8")
        return e.code, e.headers.get("Content-Type"), json.loads(corpo)
    except urllib.error.URLError as e:
        return None, None, f"Erro de conexão com {url}: {e.reason}"


if __name__ == "__main__":
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000"
    rotas = [
        "/health",
        "/equipamentos",
        "/vulnerabilidades",
        "/risco",
        "/equipamentos/999999",  # Valida retorno 404 Not Found
    ]

    print(f"=== Cliente HTTP ({base_url}) ===\n")
    for rota in rotas:
        status, tipo, dados = consultar_rota(base_url, rota)
        print(f"GET {rota} -> Status: {status} | Content-Type: {tipo}")
        print(
            json.dumps(dados, indent=2, ensure_ascii=False)
            if isinstance(dados, (dict, list))
            else dados
        )
        print("-" * 55)
