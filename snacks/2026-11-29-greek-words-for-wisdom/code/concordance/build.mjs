import {readFileSync, writeFileSync} from 'node:fs';
import {inspector, kwicWindow} from './render.mjs';

const [destination] = process.argv.slice(2);
if (!destination) throw new Error('Give the destination HTML file as the first argument.');
const read = name => readFileSync(new URL(name, import.meta.url), 'utf8');
const style = read('inspector.css');
const script = read('inspector.js');
writeFileSync(destination, `<style>${style}</style>\n${inspector}\n<script>{\n${kwicWindow.toString()}\n${script}\n}</script>\n`);
