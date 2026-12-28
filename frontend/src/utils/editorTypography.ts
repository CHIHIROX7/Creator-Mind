import { Mark } from '@tiptap/vue-3'

export const fontFamilies = [
  { label: '默认字体', value: '' },
  { label: '宋体', value: 'SimSun, serif' },
  { label: '微软雅黑', value: 'Microsoft YaHei, sans-serif' },
  { label: '楷体', value: 'KaiTi, serif' },
  { label: '黑体', value: 'SimHei, sans-serif' },
  { label: '衬线英文', value: 'Georgia, serif' },
]
export const fontSizes = [14, 16, 18, 20, 24, 28, 32]
const validFamily = (value: unknown) => {
  const normalized = typeof value === 'string' ? value.replace(/["']/g, '') : value
  return fontFamilies.some(font => font.value === normalized) ? normalized : null
}
const validSize = (value: unknown) => fontSizes.some(size => `${size}px` === value) ? value : null
const validColor = (value: unknown) => typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value) ? value : null
function parseColor(value: string) {
  if (validColor(value)) return value
  const rgb = value.match(/^rgb\(\s*(\d+),\s*(\d+),\s*(\d+)\s*\)$/)
  return rgb && rgb.slice(1).every(number => Number(number) <= 255)
    ? '#' + rgb.slice(1).map(number => Number(number).toString(16).padStart(2, '0')).join('') : null
}

export const TextStyle = Mark.create({
  name: 'textStyle',
  addAttributes() {
    return {
      fontFamily: { default: null, parseHTML: element => validFamily(element.style.fontFamily), renderHTML: () => ({}) },
      fontSize: { default: null, parseHTML: element => validSize(element.style.fontSize), renderHTML: () => ({}) },
      color: { default: null, parseHTML: element => parseColor(element.style.color), renderHTML: () => ({}) },
      backgroundColor: { default: null, parseHTML: element => parseColor(element.style.backgroundColor), renderHTML: () => ({}) },
    }
  },
  parseHTML() { return [{ tag: 'span' }] },
  renderHTML({ mark }) {
    const styles = [
      ['font-family', validFamily(mark.attrs.fontFamily)],
      ['font-size', validSize(mark.attrs.fontSize)],
      ['color', validColor(mark.attrs.color)],
      ['background-color', validColor(mark.attrs.backgroundColor)],
    ].filter(([, value]) => value).map(([property, value]) => `${property}:${value}`).join(';')
    return ['span', styles ? { style: styles } : {}, 0]
  },
})
export const Underline = Mark.create({
  name: 'underline',
  parseHTML() { return [{ tag: 'u' }] },
  renderHTML() { return ['u', {}, 0] },
})
