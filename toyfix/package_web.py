from pathlib import Path
import gzip, shutil, zipfile
root=Path("out/web")
wasm=root/"index.wasm"
raw=wasm.read_bytes()
assert raw[:4]==b"\0asm"
packed=gzip.compress(raw,compresslevel=9,mtime=0)
(root/"engine.bin").write_bytes(packed)
assert gzip.decompress(packed)==raw
# Fetch the compressed engine as a static asset and expose the original WASM
# response to Godot. No worker, function or third-party hosting required.
script=r"""<script>
(() => {
  const realFetch = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, location.href);
    if (url.origin === location.origin && url.pathname.endsWith('/index.wasm')) {
      if (!('DecompressionStream' in window)) throw Error('Please update your browser to play this game.');
      const packed = await realFetch(new URL('engine.bin', url), {cache:'force-cache'});
      if (!packed.ok) throw Error('Game engine download failed: '+packed.status);
      const bytes = packed.body.pipeThrough(new DecompressionStream('gzip'));
      return new Response(bytes, {headers:{'Content-Type':'application/wasm','Content-Length':'__SIZE__'}});
    }
    return realFetch(input,init);
  };
})();
</script>""".replace("__SIZE__",str(len(raw)))
html=root/"index.html"
s=html.read_text()
assert "</head>" in s
html.write_text(s.replace("</head>",script+"\n</head>",1))
wasm.unlink()
(root/"_headers").write_text("/engine.bin\n  Content-Type: application/octet-stream\n  Cache-Control: public, max-age=3600\n")
for p in root.rglob("*"):
    if p.is_file():
        assert p.stat().st_size<25*1024*1024, f"Cloudflare asset too large: {p}"
with zipfile.ZipFile("out/toyfix-cloudflare.zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in root.rglob("*"):
        if p.is_file():z.write(p,p.relative_to(root))
with zipfile.ZipFile("out/toyfix-cloudflare.zip") as z:
    assert z.testzip() is None and "index.html" in z.namelist()
print("CLOUDFLARE_PACKAGE_OK",len(raw),len(packed))
