import { useRef, useState } from "react";
import { motion } from "framer-motion";
import { FileUp, LoaderCircle, UploadCloud } from "lucide-react";
import { api } from "../../services/api";
import type { Paper } from "../../types/paper";

interface Props {
  onUploaded: (paper: Paper) => void;
}

export function UploadZone({ onUploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState<number>();
  const [error, setError] = useState("");

  const upload = async (file?: File) => {
    if (!file) return;
    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF file.");
      return;
    }
    setError("");
    setProgress(0);
    try {
      const paper = await api.uploadPaper(file, setProgress);
      onUploaded(paper);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
      setProgress(undefined);
    }
  };

  return (
    <motion.div
      className={`upload-zone ${dragging ? "dragging" : ""}`}
      whileHover={{ y: -2 }}
      onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        void upload(event.dataTransfer.files[0]);
      }}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        hidden
        onClick={(event) => event.stopPropagation()}
        onChange={(event) => void upload(event.target.files?.[0])}
      />
      <div className="upload-icon">
        {progress !== undefined ? <LoaderCircle className="spin" size={26} /> : <UploadCloud size={26} />}
      </div>
      <div>
        <h3>{progress !== undefined ? `Uploading ${progress}%` : "Drop your research paper here"}</h3>
        <p>{progress !== undefined ? "Preparing secure PDF processing..." : "or click to browse • PDF up to 50 MB"}</p>
      </div>
      {progress !== undefined && <div className="progress"><span style={{ width: `${progress}%` }} /></div>}
      {error && <p className="error-text"><FileUp size={14} /> {error}</p>}
    </motion.div>
  );
}
