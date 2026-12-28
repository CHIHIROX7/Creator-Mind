import { expect, it } from 'vitest'
import { Editor } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import { TextStyle, Underline } from './editorTypography'

it('preserves selected font styles in JSON and exported HTML, and clears them', () => {
  const editor = new Editor({ extensions: [StarterKit, TextStyle, Underline], content: '<p>带排版的文章</p>' })
  editor.chain().selectAll().setMark('textStyle', { fontFamily: 'SimSun, serif', fontSize: '24px', color: '#224466', backgroundColor: '#fff1a8' }).toggleMark('underline').run()
  const restored = new Editor({ extensions: [StarterKit, TextStyle, Underline], content: editor.getJSON() })
  expect(restored.getHTML()).toContain('font-size: 24px')
  expect(restored.getHTML()).toContain('color: rgb(34, 68, 102)')
  expect(restored.getHTML()).toContain('<u>')
  const pasted = new Editor({ extensions: [StarterKit, TextStyle, Underline], content: restored.getHTML() })
  expect(pasted.getHTML()).toContain('background-color: rgb(255, 241, 168)')
  expect(pasted.getHTML()).toContain('font-family: SimSun, serif')
  restored.chain().selectAll().unsetAllMarks().run()
  expect(restored.getHTML()).toBe('<p>带排版的文章</p>')
  editor.destroy(); restored.destroy(); pasted.destroy()
})
