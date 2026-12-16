// Public landing page: hero, about, features, how it works, technology, contact.
// Put your photos in frontend/public: hero.jpg, about-1.jpg, about-2.jpg, about-3.jpg
const TEAM_EMAIL = "team@example.com"; // change to your team email

const features = [
  ["Plate Detection", "A YOLO model finds the number plate in the vehicle photo, even in busy scenes."],
  ["Text Recognition", "Two OCR engines (EasyOCR and fast-plate-ocr) read the characters on the plate."],
  ["Plate Validation", "Results are checked against the Indian number plate format to avoid wrong reads."],
  ["Detection History", "Every detection is saved in a database with the image, plate and time."],
  ["Live Dashboard", "See the latest result, total detections and average confidence in one place."],
  ["Simple Upload", "Drag and drop a photo or browse. The result appears in a few seconds."],
];

const steps = [
  ["Upload", "The user uploads a photo of a vehicle."],
  ["Detect", "YOLO locates the number plate in the image."],
  ["Read", "OCR reads the characters from the plate."],
  ["Validate", "The text is checked against the plate format."],
  ["Save", "The result and image are stored and shown on the dashboard."],
];

const tech = ["React", "Vite", "Python", "Flask", "SQLite", "OpenCV", "YOLO (Ultralytics)", "EasyOCR", "fast-plate-ocr"];

const about = [
  ["Plate detection", "about1.jpeg"],
  ["Highway monitoring", "about2.jpeg"],
  ["Automatic identification", "about3.jpeg"],
];

const go = (id) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });

export default function Home({ onStart }) {
  return (
    <div>
      <nav className="nav">
        <div className="logo">Smart<span>Plate</span> AI</div>
        <div className="links">
          {[["Home", "top"], ["About", "about"], ["Features", "features"], ["How It Works", "how"],
             ["Contact", "contact"]].map(([label, id]) => (
            <button key={id} onClick={() => go(id)}>{label}</button>
          ))}
        </div>
        <button className="btn" style={{ marginTop: 0 }} onClick={onStart}>Open Dashboard</button>
      </nav>

      <header id="top" className="hero">
        <div>
          <h1>Automatic Number Plate Recognition with <span>AI</span></h1>
          <p>Upload a vehicle photo and Smart Plate AI detects the number plate and reads
            the registration number automatically using YOLO and OCR.</p>
          <button className="btn" onClick={onStart}>Get Started</button>
          <button className="btn outline" onClick={() => go("about")}>Learn More</button>
        </div>
      </header>

      <section id="about" className="section">
        <h2>About ANPR</h2>
        <p className="lead">
          <b>What is ANPR?</b> Automatic Number Plate Recognition is a technology that finds a
          vehicle's number plate in an image and converts it into text. <b>Why is it needed?</b>{" "}
          Checking vehicles by hand is slow and error-prone, so parking lots, toll booths,
          society gates and traffic departments use ANPR to identify vehicles automatically.
        </p>
        <div className="grid">
          {about.map(([title, file]) => (
            <div key={file} className="imgcard" style={{ background: `url(/${file}), linear-gradient(135deg,#101c3a,#22305c)` }}>
              <span>{title}</span>
            </div>
          ))}
        </div>
      </section>

      <section id="features" className="section grey">
        <h2>Features</h2>
        <p className="lead">Everything needed to go from a photo to a stored number plate record.</p>
        <div className="grid">
          {features.map(([t, d]) => (
            <div key={t} className="tile"><h3>{t}</h3><p>{d}</p></div>
          ))}
        </div>
      </section>

      <section id="how" className="section">
        <h2>How It Works</h2>
        <p className="lead">Five simple steps from image to result.</p>
        <div className="grid">
          {steps.map(([t, d], i) => (
            <div key={t} className="step">
              <div className="num">{i + 1}</div>
              <div><h3 style={{ margin: "0 0 6px", color: "#101c3a" }}>{t}</h3>
                <p style={{ margin: 0, color: "#4b5775" }}>{d}</p></div>
            </div>
          ))}
        </div>
      </section>

      <section id="contact" className="section contact">
        <h2>Contact Us</h2>
        <p className="lead">Smart Plate AI is a student project by ITM Group of Institutions.
          Write to us at <a href={`mailto:${TEAM_EMAIL}`}>{TEAM_EMAIL}</a>.</p>
        <button className="btn" onClick={onStart}>Try the Dashboard</button>
      </section>

      <footer className="footer">© 2026 Smart Plate AI. All rights reserved.</footer>
    </div>
  );
}
