import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import DataDisplay from './components/DataDisplay';
import './App.css';

function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  return (
    <div className="app">
      <div className="container">
        <h1 className="title">Credit Card Statement Parser</h1>
        <p className="subtitle">Upload your credit card statement PDF to extract key information</p>
        
        <FileUpload 
          onSuccess={(result) => {
            setData(result);
            setError(null);
          }}
          onError={(err) => {
            setError(err);
            setData(null);
          }}
          onLoading={setLoading}
        />
        
        {loading && <div className="loading">Processing PDF...</div>}
        
        {error && (
          <div className="error">
            <strong>Error:</strong> {error}
          </div>
        )}
        
        {data && <DataDisplay data={data} />}
      </div>
    </div>
  );
}

export default App;

