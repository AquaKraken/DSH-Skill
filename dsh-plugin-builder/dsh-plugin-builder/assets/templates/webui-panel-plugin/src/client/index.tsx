// CLIENT half — runs in the browser bundle (package.json "dsh.client.platform": "web").
// Registers a component into a slot and talks to the host ONLY through the RPC
// bridge — never import Node-only modules here.
import type { ClientContext } from '@deepseek-ai/dsh-client-runtime/client'
import type { ConnectionHandle } from '@deepseek-ai/dsh-client-connection/client'
import { PanelView } from './PanelView.tsx'

export const inject = ['connection', 'slots']

export async function apply(ctx: ClientContext): Promise<void> {
  const connection = (ctx as unknown as { connection: ConnectionHandle }).connection

  ctx.effect(
    () => ctx.slots.inject('settings.section', () => ctx.slots.register(
      { name: 'settings.section', key: 'dsh-my-panel' },
      props => <PanelView {...props} connection={connection} />,
    )),
    'dsh-my-panel: settings card',
  )
}
