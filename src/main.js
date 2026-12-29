import '@fontsource/bowlby-one'; import '@fontsource-variable/sofia-sans-semi-condensed'; import './style.css';
import { App } from './app.js';
const app = (window.game = new App());
app.boot().catch((e) => { console.error(e); document.getElementById('ui').innerHTML = '<div class="sheet mid"><h2>This browser could not start the game</h2><p>It needs WebGL 2. Try a current version of Chrome, Edge, Firefox or Safari.</p></div>'; });
