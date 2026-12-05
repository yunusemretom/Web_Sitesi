// One-off CMS curation for the v4 redesign. Only facts confirmed by LinkedIn / repos are written.
// Run from studio/: npx sanity exec seed/curate-cms.mjs --with-user-token
import { createRequire } from 'node:module';
const { getCliClient } = createRequire(import.meta.url)('sanity/cli');
const client = getCliClient({ apiVersion: '2025-01-01' });

const projects = {
  'project-manual-flight-controller-pcb': { domains: ['embedded', 'electronics', 'uav'], verification: ['designed'] },
  'project-manual-nobetci-gnss': { domains: ['electronics', 'embedded', 'uav'], stage: 'concept' },
  'project-manual-uav-systems': { domains: ['uav'] },
  'project-github-yer-istasyonu': { domains: ['software', 'uav'], verification: ['implemented'] },
  'project-github-astr1': { domains: ['robotics', 'software'], featured: true, verification: ['implemented', 'simulated'] },
  'project-github-dogfight': { domains: ['uav', 'vision'], featured: true, verification: ['designed', 'implemented', 'simulated'] },
  'project-github-firefly': { domains: ['uav', 'software'], verification: ['implemented', 'simulated'] },
  'project-github-celik-kubbe': { domains: ['robotics', 'vision', 'embedded'], featured: true, verification: ['designed', 'implemented'] },
  'project-github-yemek-kart-projesi': { domains: ['embedded', 'electronics'] },
  'project-github-tom-ai': { domains: ['software'], verification: ['implemented'] },
  'project-github-web-sitesi': { domains: ['software'], verification: ['implemented'] },
  'project-github-gazebo-simulation': { domains: ['uav', 'robotics'] },
  'project-github-underwater-vehicle': { domains: ['vision', 'robotics'] }
};

const competitions = {
  'competition-savasan-iha': { level: 'university' },
  'competition-celik-kubbe': { level: 'university' },
  'competition-savasan-drone': { level: 'university' },
  'competition-linkedin-aquila-2023': { level: 'highschool', outcome: 'award' },
  'competition-linkedin-yunus-2023': { level: 'highschool', outcome: 'participated' },
  'competition-linkedin-nova-2022': { level: 'highschool', outcome: 'finalist' },
  'competition-linkedin-fetgem-2022': { level: 'highschool', outcome: 'finalist' }
};

async function run() {
  const tx = client.transaction();
  Object.entries(projects).forEach(([id, set]) => tx.patch(id, p => p.set(set)));
  Object.entries(competitions).forEach(([id, set]) => tx.patch(id, p => p.set(set)));

  const profile = await client.fetch('*[_type == "profile" && !(_id in path("drafts.**"))][0]{_id, education}');
  if (profile && !(profile.education && profile.education.length)) {
    tx.patch(profile._id, p => p.set({
      education: [
        { _key: 'aybu', institution: 'Ankara Yıldırım Beyazıt Üniversitesi', program: 'Bilgisayar Mühendisliği (Lisans)', startYear: 2025, endYear: 2030 },
        { _key: 'fglise', institution: 'Fethi Gemuhluoğlu Fen Lisesi', program: 'Sayısal', startYear: 2020, endYear: 2024 }
      ]
    }));
  }
  const res = await tx.commit();
  console.log('Committed', res.documentIds.length, 'document changes');
}

run().catch(err => { console.error(err.message); process.exit(1); });
