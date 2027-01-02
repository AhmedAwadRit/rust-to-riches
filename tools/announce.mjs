// Posts the patch notes of a version to the webhook: node tools/announce.mjs announce/0.3.1.md [--dry]
// The address is in the repository secret RUST_TO_RICHES and is never printed. The logs of a public repository can be read by anybody.
import { readFileSync } from 'node:fs'

const REPO = process.env.GITHUB_REPOSITORY || 'AhmedAwadRit/rust-to-riches'
const [file, flag] = process.argv.slice(2)
const stop = why => { console.error(why); process.exit(1) }

const [, head, body] = readFileSync(file, 'utf8').replace(/\r/g, '').match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/) || stop('no head in ' + file)
const note = Object.fromEntries(head.split('\n').map(l => [l.slice(0, l.indexOf(':')), l.slice(l.indexOf(':') + 1).trim()]))
const text = body.trim()
if (text.length > 4000) stop(`${text.length} characters, and 4000 fit into one post`)

// Only what can really be downloaded is announced.
const key = process.env.GH_TOKEN
const answer = await fetch(`https://api.github.com/repos/${REPO}/releases/tags/${note.version}`, { headers: { 'User-Agent': 'announce', ...(key && { Authorization: `Bearer ${key}` }) } })
if (!answer.ok) stop(`no release ${note.version}: ${answer.status}`)
const release = await answer.json()
const links = [['windows', 'Windows'], ['mac', 'Mac']].flatMap(([id, name]) => {
  const a = release.assets.find(x => x.name.endsWith(`-${id}.zip`) && x.state === 'uploaded')
  return a ? [{ name, label: `Download (${Math.round(a.size / 1e6)} MB)`, url: a.browser_download_url }] : []
})
if (!links.length) stop(`nothing to download in ${note.version}`)
links.push({ name: 'More', label: 'Pictures and details', url: release.html_url })

const discord = {
  ...(note.avatar && { avatar_url: note.avatar }), // without it the webhook keeps the picture and the name from its own settings
  allowed_mentions: { parse: [] },
  embeds: [{
    title: note.title, url: release.html_url, description: text, color: 0xe8772e,
    fields: links.map(l => ({ name: l.name, value: `[${l.label}](${l.url})`, inline: true })),
    ...(note.image && { image: { url: note.image } }),
  }],
}
const slack = { text: [`*<${release.html_url}|${note.title}>*`, text.replace(/\*\*(.+?)\*\*/g, '*$1*').replace(/^- /gm, '• '), links.map(l => `${l.name}: <${l.url}|${l.label}>`).join('\n')].join('\n\n') }

if (flag === '--dry') { console.log(JSON.stringify(discord, null, 1)); process.exit() }

let to
try { to = new URL((process.env.WEBHOOK || '').trim()) } catch { stop('The secret RUST_TO_RICHES is empty or is not a web address.') }
const isDiscord = /(^|\.)discord(app)?\.com$/.test(to.hostname)
const isSlack = to.hostname === 'hooks.slack.com'
if (process.env.ANNOUNCE_TEST !== '1' && !isDiscord && !isSlack) stop('The webhook is neither from Discord nor from Slack. This job does not know how to talk to it.')
if (!isSlack) to.searchParams.set('wait', 'true') // Discord then answers with the post it has made
const r = await fetch(to, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isSlack ? slack : discord) }).catch(() => stop('The webhook cannot be reached.'))
if (!r.ok) stop(`The webhook said no: ${r.status}`)
const made = isSlack ? null : await r.json().catch(() => null)
console.log(`${note.title} is posted to ${isSlack ? 'Slack' : 'Discord'} (${r.status})${made?.embeds ? `, ${made.embeds[0]?.description?.length} characters, ${made.embeds[0]?.fields?.length} links` : ''}`)
