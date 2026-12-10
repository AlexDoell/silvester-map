import { defineCustomElement } from 'vue'
import leafletCss from 'leaflet/dist/leaflet.css?inline'
import SilvesterMap from './components/SilvesterMap.vue'

const styles = [
  leafletCss,
  `
    :host { display: block; width: 100%; height: 100%; }
    * { box-sizing: border-box; }
    .map-shell { position: relative; width: 100%; height: 100vh; min-height: 420px; background: #e8e8e8; font-family: Arial, sans-serif; z-index: 1 }
    .map-canvas { position: absolute; inset: 0; }
    .map-controls { position: absolute; z-index: 1000; top: 12px; right: 12px; padding: 10px 12px; background: rgba(255,255,255,.96); border-radius: 4px; box-shadow: 0 1px 5px rgba(0,0,0,.35); font-size: 14px; }
    .map-controls label { display: flex; gap: 8px; align-items: center; margin: 4px 0; cursor: pointer; }
    .poi-card { position: absolute; z-index: 1000; left: 12px; bottom: 24px; max-width: min(380px, calc(100% - 24px)); padding: 12px 14px; background: rgba(255,255,255,.97); border-radius: 4px; box-shadow: 0 1px 5px rgba(0,0,0,.35); font: 14px/1.4 Arial, sans-serif; }
    .poi-card h2 { margin: 0 0 5px; font-size: 16px; }
    .poi-card p { margin: 3px 0}
    .poi-card p.radius1 {border-left: 5px solid #e31a1c;padding-left: 5px;}
    .poi-card p.radius2 {border-left: 5px solid #ff7f00;padding-left: 5px;}
    .leaflet-container { width: 100%; height: 100%; background: #e8e8e8; }
    .locate-button {width: 100%;margin-top: 10px;padding: 8px 10px;border: 1px solid #aaa;border-radius: 4px;background: #fff;cursor: pointer;font: inherit;}
    .locate-button:disabled {cursor: wait;opacity: 0.65;}
    .location-status {max-width: 240px;margin: 8px 0 0;font-size: 12px;line-height: 1.4;}
  `,
]

const SilvesterMapElement = defineCustomElement(SilvesterMap, { styles })

if (!customElements.get('silvester-map')) {
  customElements.define('silvester-map', SilvesterMapElement)
}