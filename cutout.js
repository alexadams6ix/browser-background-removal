import * as ort from 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/ort.all.min.mjs';
ort.env.wasm.wasmPaths = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/';

const SIDE = 320, MEAN = [0.485, 0.456, 0.406], STD = [0.229, 0.224, 0.225];
let session;
export const load = async (url, device = 'wasm') => { session = await ort.InferenceSession.create(url, { executionProviders: [device] }); };

/** A photo (Blob or ImageBitmap) in, a canvas with a transparent background out. */
export async function cutOut(source) {
  const photo = await createImageBitmap(source);
  const small = new OffscreenCanvas(SIDE, SIDE).getContext('2d');
  small.drawImage(photo, 0, 0, SIDE, SIDE);
  const rgba = small.getImageData(0, 0, SIDE, SIDE).data;
  const input = new Float32Array(3 * SIDE * SIDE);
  for (let i = 0; i < SIDE * SIDE; i++)
    for (let c = 0; c < 3; c++) input[c * SIDE * SIDE + i] = (rgba[i * 4 + c] / 255 - MEAN[c]) / STD[c];

  const out = await session.run({ [session.inputNames[0]]: new ort.Tensor('float32', input, [1, 3, SIDE, SIDE]) });
  const map = out[session.outputNames[0]].data;
  let low = Infinity, high = -Infinity;
  for (const v of map) { if (v < low) low = v; if (v > high) high = v; }

  const mask = small.createImageData(SIDE, SIDE);
  for (let i = 0; i < map.length; i++) {
    const t = Math.min(1, Math.max(0, ((map[i] - low) / (high - low) - 0.1) / 0.52));
    mask.data[i * 4 + 3] = 255 * t * t * (3 - 2 * t);
  }
  small.putImageData(mask, 0, 0);

  const full = new OffscreenCanvas(photo.width, photo.height), ctx = full.getContext('2d');
  ctx.drawImage(photo, 0, 0);
  ctx.globalCompositeOperation = 'destination-in';
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(small.canvas, 0, 0, photo.width, photo.height);
  return full;
}
