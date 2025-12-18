import React, { useState } from 'react';
import axios from 'axios';
import './FileUpload.css';

const FileUpload = ({ onSuccess, onError, onLoading }) => {
  const [file, setFile] = useState(null);
  const [fileName, setFileName] = useState('');

  const handleFileChange = (e) => {
    const f = e.target.files[0];
    if (f && f.type !== 'application/pdf') {
      onError('Please select a PDF file');
      return;
    }
    if (f) {
      setFile(f);
      setFileName(f.name);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      onError('Please select a file first');
      return;
    }

    const formData = new FormData();
    formData.append('file', file);

    onLoading(true);
    onError(null);

    try {
      const res = await axios.post('http://localhost:5001/api/upload', formData);
      onSuccess(res.data);
    } catch (err) {
      if (err.response && err.response.data && err.response.data.error) {
        onError(err.response.data.error);
      } else {
        onError('Upload failed. Try again.');
      }
    } finally {
      onLoading(false);
    }
  };

  return (
    <div className="file-upload">
      <div className="file-input-wrapper">
        <input
          type="file"
          id="file-input"
          accept=".pdf"
          onChange={handleFileChange}
          className="file-input"
        />
        <label htmlFor="file-input" className="file-label">
          Choose PDF File
        </label>
        {fileName && <span className="file-name">{fileName}</span>}
      </div>
      <button onClick={handleUpload} className="upload-button" disabled={!file}>
        Upload & Parse
      </button>
    </div>
  );
};

export default FileUpload;

