// One-off curation run: hide low-signal repos, fix titles/summaries, attach real images.
// Run from studio/: npx sanity exec seed/curate-projects.mjs --with-user-token
import { createRequire } from 'node:module';
const { getCliClient } = createRequire(import.meta.url)('sanity/cli');
import fs from 'node:fs';
import path from 'node:path';

const client = getCliClient({ apiVersion: '2025-01-01' });
const IMG_DIR = process.env.IMG_DIR;

const HIDE = [
  'project-github-basituygulamaserisi',
  'project-github-pomodora',
  'project-github-butce-takibi',
  'project-github-yks-sayaci',
  'project-github-boncuk',
  'project-github-otonom-iha',
  'project-github-autonomous-uav'
];

const TEXT = {
  'project-github-firefly': {
    order: 55,
    title: { tr: 'FIREFLY — Kamikaze Drone Takip Kontrolcüsü', en: 'FIREFLY — Kamikaze Drone Pursuit Controller' },
    summary: {
      tr: 'TEKNOFEST Savaşan Drone için otonom takip kontrolcüsü: Unreal Engine simülatörüne TCP ile bağlanır, manevra yapan hava hedefinin durumunu genişletilmiş Kalman filtresiyle kestirir ve kademeli PID ile takip pozisyonunu korur.',
      en: 'Autonomous pursuit controller for the TEKNOFEST Drone of War competition: connects to an Unreal Engine simulator over TCP, estimates a maneuvering aerial target with an extended Kalman filter and holds a trailing intercept position with cascaded PID control.'
    }
  },
  'project-github-astr1': {
    order: 45,
    title: { tr: 'ASTRO V1 — ROS 2 Servis Robotu', en: 'ASTRO V1 — ROS 2 Service Robot' },
    summary: {
      tr: 'Navigasyon yapabilen, tanıdığı kişileri yüz ve sesinden tanıyan ve Türkçe sesli sohbet edebilen ROS 2 tabanlı iç mekân servis robotu. Test altyapısı, Nav2/SLAM navigasyonu, Gazebo simülasyonu ve ses entegrasyonuna katkı verdim.',
      en: 'ROS 2 indoor service robot that navigates, recognizes people by face and voice, and holds spoken conversations in Turkish. I contributed the test infrastructure, Nav2/SLAM navigation, Gazebo simulation and audio integration.'
    }
  },
  'project-github-web-sitesi': {
    order: 150,
    title: { tr: 'Kişisel Web Sitesi', en: 'Personal Website' },
    summary: {
      tr: 'Bu site: Express ve EJS ile sunucu tarafında üretilen, Sanity CMS ve GitHub API ile beslenen iki dilli portfolyo.',
      en: 'This site: a bilingual portfolio rendered server-side with Express and EJS, fed by Sanity CMS and the GitHub API.'
    }
  }
};

const IMAGES = {
  'project-github-celik-kubbe': { cover: 'celik-4.png', gallery: ['celik-1.png', 'celik-2.png', 'celik-3.png'] },
  'project-manual-uav-systems': { cover: 'yer-2.jpg', hotspot: { x: 0.5, y: 0.35, width: 1, height: 1 } },
  'project-github-yer-istasyonu': { cover: 'yer-1.png' }
};

async function upload(file) {
  const asset = await client.assets.upload('image', fs.createReadStream(path.join(IMG_DIR, file)), { filename: file });
  return asset._id;
}

const imageRef = (id, extra = {}) => ({ _type: 'image', asset: { _type: 'reference', _ref: id }, ...extra });

async function run() {
  if (!IMG_DIR) throw new Error('IMG_DIR is required');
  const tx = client.transaction();
  HIDE.forEach(id => tx.patch(id, p => p.set({ hidden: true })));
  Object.entries(TEXT).forEach(([id, data]) => tx.patch(id, p => p.set(data)));

  for (const [id, spec] of Object.entries(IMAGES)) {
    const coverId = await upload(spec.cover);
    const set = { coverImage: imageRef(coverId, spec.hotspot ? { hotspot: spec.hotspot } : {}) };
    if (spec.gallery) {
      const ids = [];
      for (const f of spec.gallery) ids.push(await upload(f));
      set.gallery = ids.map((a, i) => imageRef(a, { _key: `g${i}` }));
    }
    tx.patch(id, p => p.set(set));
  }

  const res = await tx.commit();
  console.log('Committed', res.documentIds.length, 'document changes');
}

run().catch(err => { console.error(err.message); process.exit(1); });
