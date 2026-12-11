import { useState, useRef } from "react";

export default function Upload({ onDetect }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [drag, setDrag] = useState(false);
  const inputRef = useRef(null);

  function pick(f) {
    if (!f) return;
    setFile(f);
    setError("");
    setPreview(f.type.startsWith("image/") ? URL.createObjectURL(f) : null);
  }

  async function submit() {
    setBusy(true);
    const msg = await onDetect(file, preview);
    if (msg) setError(msg);
    setBusy(false);
  }

  return (
    <div className="card">
      <h3>Upload vehicle image or video</h3>
      <div
        className={"drop" + (drag ? " drag" : "")}
        onClick={() => inputRef.current.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); }}
      >
        <p><b>Photo yahan drop karo</b> ya click karke chuno</p>
        <p>{file ? file.name : "JPG, PNG ya video"}</p>
        <input ref={inputRef} type="file" accept="image/*,video/*" hidden
          onChange={(e) => pick(e.target.files[0])} />
      </div>
      {preview && <img className="preview" src={preview} alt="preview" />}
      {error && <div className="err">{error}</div>}
      <button className="btn" disabled={!file || busy} onClick={submit}>
        {busy ? "Detect ho raha hai..." : "Detect number plate"}
      </button>
    </div>
  );
}