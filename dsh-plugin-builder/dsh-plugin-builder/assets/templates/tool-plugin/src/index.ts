// Minimal, complete tool plugin — see references/architecture.md §2 for the
// annotated walkthrough of every piece here.
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'dsh-my-tool'
export const inject = ['tools'] // don't run apply() until the tool registry exists

export function apply(ctx: Context) {
  ctx.tools.register(defineTool({
    name: 'my_tool',
    description: 'Replace with a clear, model-facing description of what this does and when to call it.',

    parameters: {
      // Every param the model can supply. Mark required ones explicitly.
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
      // Pure projection of `value` into model/UI content — safe to re-run on replay.
      render: (_args, value) => [{ type: 'text', text: value.result }],
    },

    async execute(args) {
      // Do the actual work here.
      return { result: `handled: ${args.input}` }
    },
  }))

  console.log('[dsh-my-tool] registered "my_tool"')
}
