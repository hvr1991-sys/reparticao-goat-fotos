// Fora do claude.ai não existe o recurso de download do gerador: aqui ele vira download comum do navegador.
if (!window.claude) window.claude = { use: async nome => {
  if (nome !== 'downloads') throw new Error('indisponível');
  return { save: async ({ filename, data }) => { const u = URL.createObjectURL(data instanceof Blob ? data : new Blob([data])), a = document.createElement('a'); a.href = u; a.download = filename; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 3e4); } };
} };
