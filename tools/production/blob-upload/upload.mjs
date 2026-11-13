import { put } from '@vercel/blob';
import { openAsBlob } from 'node:fs';
const [file, key] = process.argv.slice(2);
if (!file || !/^interior\/[A-Za-z][A-Za-z0-9_]*\/[A-Za-z][A-Za-z0-9_]*\/\d+\.\d+\.\d+\/[a-f0-9]{64}\.glb$/.test(key ?? '')) {
  process.stderr.write('Invalid immutable Family/Form/version/SHA path');
  process.exit(2);
}
if (!process.env.BLOB_READ_WRITE_TOKEN) {
  process.stderr.write('Missing Vercel Blob token');
  process.exit(2);
}
try {
  const blob = await openAsBlob(file, { type: 'model/gltf-binary' });
  const result = await put(key, blob, {
    access: 'public',
    addRandomSuffix: false,
    allowOverwrite: false,
    contentType: 'model/gltf-binary',
    token: process.env.BLOB_READ_WRITE_TOKEN,
  });
  process.stdout.write(JSON.stringify({ url: result.url, pathname: result.pathname }));
} catch (error) {
  process.stderr.write('Vercel Blob upload failed; inspect network/store permissions without printing credentials');
  process.exit(2);
}
