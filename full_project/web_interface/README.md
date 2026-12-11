# Browser interface

| File | What it does | Produces |
|---|---|---|
| `index.html` | Defines the upload, preview, result, batch and status sections | Page structure |
| `styles.css` | Controls layout, colors, responsive behavior and detection overlays | Visual presentation |
| `app.js` | Sends images to `/predict`, renders boxes/results, handles folders and downloads CSV | Browser behavior and batch CSV |

The interface is served by `../model_web_app.py`. It does not load model weights
directly. Keep the `/predict` response format compatible when the future model is
integrated.

