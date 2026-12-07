#!/usr/bin/env python3
"""Aplica a marca Remote MMD sobre o codigo do RustDesk.

Roda no GitHub Actions logo apos o checkout (inclusive do submodulo hbb_common).
Cada substituicao confere se o texto original existe: se o RustDesk mudar o
codigo e algo nao bater, a compilacao para aqui, em vez de sair um cliente
sem a marca ou apontando para o servidor errado.

Uso: python branding/apply_branding.py   (a partir da raiz do repositorio)
"""
import os
import re
import shutil
import sys

APP_NAME = "RemoteMMD"            # nome interno: sem espaco (vira nome do servico do Windows)
DISPLAY_NAME = "Remote MMD"       # nome exibido nas propriedades do executavel
COMPANY = "MMD"
SERVER = "remoto.mmd.com.br"
KEY = "kPv7Am67Z+FLHhYKju+LHpP4mWfFWBmXcpXTUCdAtxg="

# Opcoes escondidas/travadas no cliente (o usuario nao consegue trocar o servidor).
# NAO usar "hide-help-cards": no Flutter ele esconde tambem o cartao "Instalar".
HIDDEN = [
    "hide-server-settings",
    "hide-proxy-settings",
    "hide-websocket-settings",
    "hide-powered-by-me",
]

# Servidor gravado como configuracao "forcada" (override), como fazem os clientes
# personalizados oficiais. Sem isso o app acha que usa o servidor publico do RustDesk
# (mostra "configure seu proprio servidor" e aplica limites de servidor publico).
OVERRIDE = {
    "custom-rendezvous-server": SERVER,
    "relay-server": SERVER,
    "key": KEY,
}

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ASSETS = os.path.join(ROOT, "branding", "assets")


def path(rel):
    return os.path.join(ROOT, rel)


def edit(rel, pairs, regex=False):
    p = path(rel)
    with open(p, "r", encoding="utf-8", newline="") as f:
        s = f.read()
    crlf = "\r\n" in s
    for old, new in pairs:
        if crlf and not regex:
            old = old.replace("\n", "\r\n")
            new = new.replace("\n", "\r\n")
        if regex:
            s2, n = re.subn(old, new, s)
        else:
            n = s.count(old)
            s2 = s.replace(old, new)
        if n == 0:
            sys.exit(f"ERRO: nao encontrei em {rel}: {old!r}")
        s = s2
        print(f"  {rel}: {n}x {old[:60]!r}")
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def copy(src, rel):
    dst = path(rel)
    if not os.path.exists(dst):
        sys.exit(f"ERRO: arquivo esperado nao existe: {rel}")
    shutil.copyfile(os.path.join(ASSETS, src), dst)
    print(f"  {rel} <- {src}")


def main():
    print("== Servidor, chave e nome ==")
    edit("libs/hbb_common/src/config.rs", [
        ('APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
         f'APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned())'),
    ])
    edit("libs/hbb_common/src/config.rs", [
        (r'pub const RENDEZVOUS_SERVERS: &\[&str\] = &\[[^\]]*\];',
         f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERVER}"];'),
        (r'pub const RS_PUB_KEY: &str = "[^"]*";',
         f'pub const RS_PUB_KEY: &str = "{KEY}";'),
    ], regex=True)

    print("== Opcoes travadas ==")
    inserts = "\n".join(
        f'        b.insert("{k}".to_owned(), "Y".to_owned());' for k in HIDDEN)
    overrides = "\n".join(
        f'        o.insert("{k}".to_owned(), "{v}".to_owned());' for k, v in OVERRIDE.items())
    edit("src/common.rs", [
        ("pub fn load_custom_client() {\n",
         "pub fn load_custom_client() {\n    remote_mmd_settings();\n"),
        ("pub fn read_custom_client(config: &str) {\n",
         "fn remote_mmd_settings() {\n"
         f'    *config::APP_NAME.write().unwrap() = "{APP_NAME}".to_owned();\n'
         "    {\n"
         "        let mut b = config::BUILTIN_SETTINGS.write().unwrap();\n"
         f"{inserts}\n"
         "    }\n"
         "    {\n"
         "        let mut o = config::OVERWRITE_SETTINGS.write().unwrap();\n"
         f"{overrides}\n"
         "    }\n"
         "}\n\n"
         "pub fn read_custom_client(config: &str) {\n"),
    ])

    print("== Propriedades do executavel ==")
    for rel in ("Cargo.toml", "libs/portable/Cargo.toml"):
        edit(rel, [
            ('ProductName = "RustDesk"', f'ProductName = "{DISPLAY_NAME}"'),
            ('FileDescription = "RustDesk Remote Desktop"',
             f'FileDescription = "{DISPLAY_NAME} - Acesso Remoto"'),
        ])
        edit(rel, [
            (r'LegalCopyright = "[^"]*"',
             'LegalCopyright = "Baseado no RustDesk (AGPL-3.0)"'),
        ], regex=True)
    edit("flutter/windows/runner/Runner.rc", [
        (r'VALUE "CompanyName", "[^"]*"', f'VALUE "CompanyName", "{COMPANY}"'),
        (r'VALUE "FileDescription", "[^"]*"',
         f'VALUE "FileDescription", "{DISPLAY_NAME} - Acesso Remoto"'),
        (r'VALUE "ProductName", "[^"]*"', f'VALUE "ProductName", "{DISPLAY_NAME}"'),
        (r'VALUE "LegalCopyright", "[^"]*"',
         'VALUE "LegalCopyright", "Baseado no RustDesk (AGPL-3.0)"'),
    ], regex=True)

    print("== Icones ==")
    copy("icon.ico", "res/icon.ico")
    copy("icon.ico", "res/tray-icon.ico")
    copy("icon.ico", "flutter/windows/runner/resources/app_icon.ico")
    copy("icon_1024.png", "res/icon.png")
    copy("icon_32.png", "res/32x32.png")
    copy("icon_64.png", "res/64x64.png")
    copy("icon_128.png", "res/128x128.png")
    copy("icon_256.png", "res/128x128@2x.png")
    # assets novos do Flutter (o app usa icon.png/logo.png quando existem)
    for src, rel in (("icon_256.png", "flutter/assets/icon.png"),
                     ("logo.png", "flutter/assets/logo.png")):
        shutil.copyfile(os.path.join(ASSETS, src), path(rel))
        print(f"  {rel} <- {src}")

    print("Marca Remote MMD aplicada.")


if __name__ == "__main__":
    main()
