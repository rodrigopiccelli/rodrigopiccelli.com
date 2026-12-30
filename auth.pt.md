# auth.md

## Visão geral

Este é um site de perfil público, sem APIs protegidas nem exigência de autenticação. Todo o conteúdo é livre para pessoas e agentes de IA.

## Nível de acesso

**Público** - não é necessário autenticar

## Recursos públicos

- **GitHub**: https://github.com/rodrigopiccelli
- **LinkedIn**: https://linkedin.com/in/rodrigopiccelli
- **Instagram**: https://www.instagram.com/rodrigopiccelli/

## Recursos para agentes

- **Sitemap**: [/sitemap.xml](/sitemap.xml)
- **Regras para robôs**: [/robots.txt](/robots.txt)
- **Índice de skills**: [/.well-known/agent-skills/index.json](/.well-known/agent-skills/index.json)
- **Catálogo de APIs**: [/.well-known/api-catalog](/.well-known/api-catalog)
- **MCP Server Card**: [/.well-known/mcp/server-card.json](/.well-known/mcp/server-card.json)

## Autenticação

Nenhuma autenticação é exigida. Todo o conteúdo é público.

## Registro de agentes (agent registration)

Não há registro de agentes hoje. Se APIs protegidas forem adicionadas no futuro, este arquivo incluiria:

```json
{
  "agent_auth": {
    "register_uri": "https://rodrigopiccelli.com.br/auth/register",
    "supported_identity_types": ["api_key", "bearer_token"],
    "credential_types": ["api_key"],
    "claim_endpoint": "https://rodrigopiccelli.com.br/.well-known/oauth-protected-resource",
    "revocation_endpoint": "https://rodrigopiccelli.com.br/auth/revoke"
  }
}
```

## Negociação de conteúdo

- **Accept: text/html** → resposta em HTML (padrão)
- **Accept: text/markdown** → resposta em Markdown
