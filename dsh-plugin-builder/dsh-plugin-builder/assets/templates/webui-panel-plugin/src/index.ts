// HOST half — see references/architecture.md §4 and references/webui-client-patterns.md.
// Owns credentials/filesystem/process access and answers the browser half over a
// loopback-scoped RPC route. Never send the browser anything privileged directly.
import type { Context } from '@deepseek-ai/cordis'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-client-connection'
import Schema from '@deepseek-ai/schemastery'

export const ConfigSchema = Schema.object({
  greeting: Schema.string().default('Hello from the host'),
})
export type Config = { greeting: string }

export const name = 'dsh-my-panel'
export const inject = ['tools', 'connection']
export const Config = ConfigSchema

export async function apply(ctx: Context, config: Config) {
  // RPC route the browser half calls into. Scope it to this plugin's own path
  // and keep it loopback-only unless you have a specific reason not to.
  ctx.effect(
    () => ctx.connection.rpc.handle(
      '/dsh-my-panel',
      async (endpoint, payload, signal) => {
        switch (endpoint) {
          case 'get-greeting':
            return { ok: true, value: { greeting: config.greeting } }
          default:
            return { ok: false, error: { code: 'bad-request', message: `Unknown endpoint ${endpoint}` } }
        }
      },
      { authority: 'loopback' },
    ),
    'dsh-my-panel: RPC handler',
  )

  // A model-callable tool is optional — include it only if the model itself
  // should be able to trigger this capability, not just the human via the UI.
  ctx.effect(
    () => ctx.tools.register({
      name: 'get_panel_greeting',
      description: 'Return the greeting configured for the panel plugin.',
      parameters: {},
      output: {
        schema: {
          type: 'object',
          properties: { greeting: { type: 'string', required: true, description: 'The configured greeting.' } },
          additionalProperties: false,
        },
        render: (_args, value) => [{ type: 'text', text: value.greeting }],
      },
      async execute() {
        return { greeting: config.greeting }
      },
    }),
    'dsh-my-panel: get_panel_greeting tool',
  )
}
