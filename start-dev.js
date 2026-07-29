const { spawn } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');

function bootLocalTools(rootDir) {
  const backend = spawn(process.execPath, ['server.js'], {
    cwd: rootDir,
    stdio: 'inherit',
    env: { ...process.env, PORT: '3000' }
  });

  const web = http.createServer((req, res) => {
    const requestPath = req.url === '/' ? '/multipay-onboarding-wizard.html' : req.url;
    const filePath = path.join(rootDir, requestPath.replace(/^\/+/, ''));

    fs.readFile(filePath, (err, data) => {
      if (err) {
        res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' });
        res.end('Not found');
        return;
      }

      res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
      res.end(data);
    });
  });

  web.listen(8000, '127.0.0.1', () => {
    console.log('Local wizard is ready at http://127.0.0.1:8000/multipay-onboarding-wizard.html');
  });

  return () => {
    backend.kill();
    web.close();
  };
}

bootLocalTools(__dirname);
