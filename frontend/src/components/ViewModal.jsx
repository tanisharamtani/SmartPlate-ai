export default function ViewModal({ item, onClose }) {
  if (!item) return null;
  return (
    <div className="modal" onClick={onClose}>
      <div className="box" onClick={(e) => e.stopPropagation()}>
        <div className="imgbox" style={{ width: "100%" }}>
          {item.img ? <img src={item.img} alt="" /> : "Vehicle image"}
        </div>
        <div className="plate">{item.plate}</div>
        <p>{item.time} · Confidence {item.conf}%</p>
        <button className="btn" onClick={onClose}>Close</button>
      </div>
    </div>
  );
}