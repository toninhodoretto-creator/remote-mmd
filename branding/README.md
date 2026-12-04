# Remote MMD

Cliente de acesso remoto da MMD, baseado no [RustDesk](https://github.com/rustdesk/rustdesk) (AGPL-3.0).

- `branding/apply_branding.py` aplica nome, icones, servidor (`remoto.mmd.com.br`) e chave
  publica do servidor sobre o codigo original, na hora da compilacao.
- `.github/workflows/remote-mmd.yml` compila o Windows x64 e publica `RemoteMMD-<versao>.exe`
  como artifact do GitHub Actions.

Para atualizar com o RustDesk original: sincronize `master` com o upstream, faca merge em
`remote-mmd` e rode o workflow "Remote MMD - Windows".
