import React, { useState } from "react";

const DocumentUploadPage: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // In a real application, you would upload the file to the backend
    console.log("Uploading file:", file);
  };

  return (
    <div className="document-upload-page">
      <h1>Upload Legal Document</h1>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="document">Select Document (PDF/DOCX):</label>
          <input
            type="file"
            id="document"
            accept=".pdf,.docx"
            onChange={handleFileChange}
          />
        </div>
        <button type="submit" disabled={!file}>
          Upload Document
        </button>
      </form>
    </div>
  );
};

export default DocumentUploadPage;
