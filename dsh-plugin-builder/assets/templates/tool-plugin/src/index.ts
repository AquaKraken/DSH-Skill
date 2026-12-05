// Minimal, complete tool plugin — see references/architecture.md §2.
// Wraps defineTool() registration in ctx.effect() for clean hot-reload/unload.
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'dsh-my-tool'
export const inject = ['tools'] // wait until the tool registry exists

export function apply(ctx: Context) {
  ctx.effect(
    () => ctx.tools.register(defineTool({
      name: 'my_tool',
      description: 'Replace with a clear, model-facing description of what this does and when to call it.',
      parameters: {
        input: { type: 'string', required: true, description: 'Describe this argument.' },
      },
      output: {
        schema: {
          type: 'object',
          properties: {
            result: { type: 'string', required: true, description: 'Describe the returned field.' },
          },
          additionalProperties: false,
        },
        // Pure projection — safe on session replay; keep <= 8,192 chars (compaction pruner budget).
        render: (_args, value) => [{ type: 'text', text: value.result }],
      },
      async execute(args, exec) {
        if (exec?.signal?.aborted) throw new Error('Aborted')
        return { result: `handled: ${args.input}` }
      },
    })),
    'dsh-my-tool: my_tool',
  )

  console.log('[dsh-my-tool] registered "my_tool"')
}
