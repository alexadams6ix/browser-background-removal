# Background removal in the browser

Five open models on the same 100 pictures, measured in Chrome.
[Try three of them on your own photo](https://alexadams6ix.github.io/browser-background-removal/): the model runs on your computer, and nothing is uploaded.

| Model | Download | Licence | Runs on | Usable, of 100 | Failed | Time per picture |
|---|---|---|---|---|---|---|
| [U-2-Netp](https://github.com/xuebinqin/U-2-Net) | 4.6 MB | Apache-2.0 | processor | 78 | 14 | 1.0 s |
| [MODNet](https://huggingface.co/Xenova/modnet) | 26 MB | Apache-2.0 | processor | 71 | 18 | 1.4 s |
| [@imgly/background-removal](https://github.com/imgly/background-removal-js) 1.7.0 | 88 MB | AGPL-3.0 | graphics card | 89 | 7 | 0.2 s |
| [ormbg](https://huggingface.co/onnx-community/ormbg-ONNX) | 88 MB | Apache-2.0 | graphics card | 91 | 9 | 0.24 s |
| [BEN2](https://huggingface.co/onnx-community/BEN2-ONNX), with a development build of ONNX Runtime | 219 MB | MIT | graphics card | 100 | 0 | 1.3 s |

"Usable" means that the cut-out overlaps the real object by more than 90% (IoU above 0.9), "failed" below 80%.
Times are the median after the first picture, without the download. MacBook with an M3 Pro, macOS 27.2.1, a clean Chrome 159, 26 December 2026.
`results.txt` has every run, also the ones that did not make it into the table.

![Five of the hard pictures and what each model kept](figures/compare.jpg)

## What did not work with the released versions

Transformers.js 4.3.2 brings a preview of ONNX Runtime 1.31.

- MODNet on the graphics card gives wrong cut-outs without an error: 0 of 100 usable. It is a [known bug](https://github.com/huggingface/transformers.js/issues/2023). With onnxruntime-web 1.33.0-dev.20261112 it is 71 of 100, at 0.11 s a picture.
- BEN2 stops with an error on the graphics card. With the same development build it runs.
- BiRefNet_lite needs 11 storage buffers in one shader, and our graphics card allows 10. It stops with an error, also with the development build. On the processor it ran out of memory.
- U-2-Netp does not run on the graphics card yet: its max pooling with `ceil_mode` is missing there.

## Run it yourself

```
python3 serve.py
```

Then open one address per model and wait for `done`:

```
http://127.0.0.1:8791/bench.html?m=u2netp&d=wasm
http://127.0.0.1:8791/bench.html?m=Xenova/modnet&d=wasm&t=fp32
http://127.0.0.1:8791/bench.html?m=onnx-community/ormbg-ONNX&d=webgpu&t=fp16
http://127.0.0.1:8791/bench.html?m=imgly&d=webgpu
http://127.0.0.1:8791/bench.html?m=onnx-community/BEN2-ONNX&d=webgpu&t=fp16&ort=1.33.0-dev.20261112-74f861c52
```

`python3 score.py` compares the results with the true edges and prints the table. It needs numpy and pillow.

## The files

- `pictures/`: the 100 test pictures. Each one is an object from our own 3D samples, set into a room or a landscape. All of it is made with AI, and the files say so in their metadata. They are not real photos, so your numbers will differ.
- `masks/`: the true edge of each object.
- `cutout.js`: U-2-Netp with nothing but onnxruntime-web, 36 lines.
- `index.html`: the page to try it.

The code is MIT. Pictures and masks are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit imagera.ai. `u2netp.onnx` is the small model of U-2-Net by Xuebin Qin and others, Apache-2.0 (`LICENSE-u2netp.txt`).

Made by the [imagera.ai](https://imagera.ai) team.
