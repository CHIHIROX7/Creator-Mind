export async function exportPng(canvas: HTMLCanvasElement, title: string) {
  const blob = await new Promise<Blob | null>(resolve => canvas.toBlob(resolve, 'image/png'))
  if (!blob) throw new Error('导出失败，请缩短节点文字后重试')
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = title.replace(/[\\/:*?"<>|]/g, '_') + '.png'
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 30000)
}
