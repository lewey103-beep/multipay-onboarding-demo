const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const DATA_FILE = path.join(__dirname, 'submissions.json');

app.use(require('cors')());
app.use(express.json({ limit: '4mb' }));

function readAll() {
  try {
    if (!fs.existsSync(DATA_FILE)) return [];
    const txt = fs.readFileSync(DATA_FILE, 'utf8') || '[]';
    return JSON.parse(txt);
  } catch (e) {
    console.error('readAll error', e);
    return [];
  }
}

function writeAll(arr) {
  fs.writeFileSync(DATA_FILE, JSON.stringify(arr, null, 2), 'utf8');
}

app.post('/api/questionnaires', (req, res) => {
  try {
    const payload = req.body || {};
    const all = readAll();
    const id = (all[0]?.id || 0) + 1; // simple incrementing id
    const record = { id, createdAt: new Date().toISOString(), payload };
    all.unshift(record);
    writeAll(all);
    res.status(201).json({ id });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to save submission' });
  }
});

app.get('/api/questionnaires', (req, res) => {
  try {
    res.json(readAll());
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Failed to read submissions' });
  }
});

const port = process.env.PORT || 3000;
app.listen(port, () => console.log(`Backend ready at http://localhost:${port}`));
