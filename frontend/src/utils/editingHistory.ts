export interface EditingLocation { at: string; position: number; label: string }
const key = (userId: string, workId: string) => `creatormind:position:v1:${userId}:${workId}`
export function editingLocation(userId: string, workId: string): EditingLocation | undefined {
  try {
    const value = JSON.parse(localStorage.getItem(key(userId, workId)) || 'null')
    if (value && Number.isInteger(value.position) && value.position >= 0 && typeof value.label === 'string' && typeof value.at === 'string') return value
  } catch { /* A missing browser position does not affect saved works. */ }
}
export function rememberEditing(userId: string, workId: string | undefined, position: number, label: string) {
  if (!workId) return
  try { localStorage.setItem(key(userId, workId), JSON.stringify({ at: new Date().toISOString(), position, label })) }
  catch { /* Work saving remains available when browser storage is full. */ }
}
