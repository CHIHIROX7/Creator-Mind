import { mount } from '@vue/test-utils'
import { afterEach, expect, it, vi } from 'vitest'
import DiagramEditor from './DiagramEditor.vue'
import type { Diagram } from '@/api/diagrams'
function diagram(): Diagram {
  return { title:'示例', template:'flowchart', input_type:'work', input_id:'w', source_title:'来源', scope:'全部', evidence:[{id:'E1',location:'第1行',excerpt:'第一步',chunk_id:null}], nodes:[{order:1,text:'第一步',time:null,status:'supported',evidence_ids:['E1']},{order:2,text:'第二步',time:null,status:'needs_review',evidence_ids:[]}] }
}
afterEach(() => vi.restoreAllMocks())
it('reorders with the keyboard and preserves the original evidence and status', async () => {
  const data = diagram()
  const view = mount(DiagramEditor, { props:{diagram:data} })
  await view.get('[aria-label^="拖动节点 1"]').trigger('keydown', {key:'ArrowDown'})
  expect(data.nodes.map(node=>node.text)).toEqual(['第二步','第一步'])
  expect(data.nodes.map(node=>node.order)).toEqual([1,2])
  expect(data.nodes[1].evidence_ids).toEqual(['E1'])
  expect(data.nodes[1].status).toBe('supported')
  await view.get('[aria-label^="拖动节点 2"]').trigger('keydown', {key:'ArrowDown'})
  expect(data.nodes).toHaveLength(2)
  view.unmount()
})
it('drops after the target with the evidence still attached to its node', async () => {
  const data=diagram()
  const view=mount(DiagramEditor,{props:{diagram:data}})
  const handle=view.get('[aria-label^="拖动节点 1"]')
  Object.defineProperty(handle.element,'setPointerCapture',{value:vi.fn()})
  const destination=view.findAll('article')[1].element
  vi.spyOn(destination,'getBoundingClientRect').mockReturnValue({top:100,height:100} as DOMRect)
  Object.defineProperty(document,'elementFromPoint',{configurable:true,value:()=>destination})
  await handle.trigger('pointerdown',{isPrimary:true,button:0,pointerId:1,clientX:5,clientY:5})
  await handle.trigger('pointermove',{pointerId:1,clientX:10,clientY:190})
  expect(view.find('.drop-after').exists()).toBe(true)
  await handle.trigger('pointerup',{pointerId:1})
  expect(data.nodes.map(node=>node.text)).toEqual(['第二步','第一步'])
  expect(data.nodes[1].evidence_ids).toEqual(['E1'])
  expect(view.find('.drag-indicator').exists()).toBe(false)
  view.unmount()
  Reflect.deleteProperty(document,'elementFromPoint')
})
it('cancels the gesture without changing the order', async () => {
  const data=diagram()
  const view=mount(DiagramEditor,{props:{diagram:data}})
  const handle=view.get('[aria-label^="拖动节点 1"]')
  Object.defineProperty(handle.element,'setPointerCapture',{value:vi.fn()})
  await handle.trigger('pointerdown',{isPrimary:true,button:0,pointerId:1,clientX:5,clientY:5})
  await handle.trigger('pointercancel',{pointerId:1})
  await handle.trigger('pointerup',{pointerId:1})
  expect(data.nodes.map(node=>node.text)).toEqual(['第一步','第二步'])
  view.unmount()
})
