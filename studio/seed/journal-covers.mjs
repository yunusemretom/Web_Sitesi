// One-off: attach illustrative covers to the journal posts and replace the UAV project cover with an illustration.
// Run from studio/: IMG_DIR=<dir> npx sanity exec seed/journal-covers.mjs --with-user-token
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const { getCliClient } = createRequire(import.meta.url)('sanity/cli');
const client = getCliClient({ apiVersion: '2025-01-01' });
const IMG_DIR = process.env.IMG_DIR;

const posts = {
  'blog-stm32-flight-controller-pcb': { file: 'cover-stm32-pcb.png', alt: 'Temsili çizim: STM32 uçuş kontrol kartında MCU, IMU, kristal ve buck regülatör yerleşimi' },
  'blog-gnss-jamming-spoofing-detection': { file: 'cover-gnss.png', alt: 'Temsili çizim: uydu gökyüzü haritası ve parazit altında düşen C/N0 değerleri' },
  'blog-ros2-px4-gazebo-simulation': { file: 'cover-tracking.png', alt: 'Temsili çizim: Gazebo simülasyonunda tespit kutusu ve hedef takip göstergeleri' }
};

async function upload(file) {
  const asset = await client.assets.upload('image', fs.createReadStream(path.join(IMG_DIR, file)), { filename: file });
  return asset._id;
}

async function run() {
  if (!IMG_DIR) throw new Error('IMG_DIR is required');
  const tx = client.transaction();
  for (const [id, { file, alt }] of Object.entries(posts)) {
    const ref = await upload(file);
    tx.patch(id, p => p.set({ coverImage: { _type: 'image', asset: { _type: 'reference', _ref: ref }, alt } }));
  }
  const uav = await upload('cover-uav-systems.png');
  tx.patch('project-manual-uav-systems', p => p.set({
    coverImage: { _type: 'image', asset: { _type: 'reference', _ref: uav }, alt: 'Temsili çizim: sabit kanatlı İHA üstten görünüş ve görev rotası' }
  }));
  const res = await tx.commit();
  console.log('Committed', res.documentIds.length, 'document changes');
}

run().catch(err => { console.error(err.message); process.exit(1); });
