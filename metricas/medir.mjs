// Medição offline de texto comum, vocabulário público o200k_base.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const ler = path => readFileSync(path, 'utf8')
const tabela = ler('saida/metricas/o200k_base.tiktoken')
if (createHash('sha256').update(tabela).digest('hex') !== '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d')
  throw Error('Tabela o200k_base inválida')
const ranks = new Map(tabela.trim().split('\n').map(l => {
  const [s, rank] = l.split(' ')
  return [Buffer.from(s,'base64').toString('latin1'), Number(rank)]
}))
const padrao = /[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}]*[\p{Ll}\p{Lm}\p{Lo}\p{M}]+(?:'s|'t|'re|'ve|'m|'ll|'d)?|[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}]+[\p{Ll}\p{Lm}\p{Lo}\p{M}]*(?:'s|'t|'re|'ve|'m|'ll|'d)?|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n/]*|\s*[\r\n]+|\s+(?!\S)|\s+/gu
function contar(texto) {
  let total = 0
  for (const parte of texto.match(padrao) ?? []) {
    const bytes = Buffer.from(parte).toString('latin1').split('')
    while (bytes.length > 1) {
      let menor = Infinity, pos = -1
      for (let i = 0; i < bytes.length - 1; i++) {
        const rank = ranks.get(bytes[i] + bytes[i+1])
        if (rank < menor) { menor = rank; pos = i }
      }
      if (pos < 0) break
      bytes.splice(pos, 2, bytes[pos] + bytes[pos+1])
    }
    total += bytes.length
  }
  return total
}
const original = ler('metricas/referencias.json')
const indice = ler('saida/metricas/referencias-top.json')
if (JSON.parse(indice).sha256 !== createHash('sha256').update(original).digest('hex'))
  throw Error('Atualize o índice com python metricas/contexto.py')
const antes = contar(original), depois = contar(indice)
console.log({antes, depois, poupados: antes-depois, percentual: (100-100*depois/antes).toFixed(2)})
