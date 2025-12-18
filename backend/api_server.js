const express = require('express');
const multer = require('multer');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const cors = require('cors');

const app = express();
app.use(cors());

const upload = multer({
  dest: './uploads',
  limits: { fileSize: 16 * 1024 * 1024 }
});

app.post('/api/upload', upload.single('file'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No file provided' });
  }

  if (!req.file.originalname.endsWith('.pdf')) {
    return res.status(400).json({ error: 'Only PDF files allowed' });
  }

  const filePath = req.file.path;
  const pythonScript = path.join(__dirname, '..', 'main.py');

  const python = spawn('python3', [pythonScript, filePath]);

  let output = '';
  let errorMsg = '';

  python.stdout.on('data', (data) => {
    output += data.toString();
  });

  python.stderr.on('data', (data) => {
    errorMsg += data.toString();
  });

  python.on('close', (code) => {
    try {
      fs.unlinkSync(filePath);
    } catch (e) {}

    if (code !== 0) {
      return res.status(400).json({
        error: 'Failed to parse PDF',
        message: errorMsg
      });
    }

    try {
      const result = JSON.parse(output);
      if (result.error) {
        return res.status(400).json({
          error: result.error,
          message: result.message
        });
      }

      res.json({
        success: true,
        parser: result.parser,
        data: result.extracted_data
      });
    } catch (e) {
      res.status(500).json({
        error: 'Failed to parse response'
      });
    }
  });

  python.on('error', (err) => {
    try {
      fs.unlinkSync(filePath);
    } catch (e) {}
    res.status(500).json({
      error: 'Failed to start Python process'
    });
  });
});

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok' });
});

const PORT = 5001;
app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});

