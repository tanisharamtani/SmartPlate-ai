export default function ResultCard({ item }) {
  if (!item) {
    return (
      <div className="card">
        <h3>Detection Result</h3>
        <div className="imgbox none">Abhi koi detection nahi. Upload page se photo daalo.</div>
      </div>
    );
  }
  return (
    <div className="card">
      <h3>Detection Result</h3>
      <div className="result">
        <div className="imgbox">
          {item.img ? <img src={item.img} alt="vehicle" /> : "Vehicle image"}
        </div>
        <div>
          <div className="muted">Plate Number</div>
          <div className="plate">{item.plate}</div>
          <span className="badge">Detected</span>{" "}
          <span className="muted">Confidence {item.conf}%</span>
        </div>
      </div>
    </div>
  );
}