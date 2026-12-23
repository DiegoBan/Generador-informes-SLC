import crearModulo from '../wasm/core.js';
export let core;
export async function iniciarCore() { core = await crearModulo(); }
