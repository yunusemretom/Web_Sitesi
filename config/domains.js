// Engineering fields: filters on the projects page and nodes on the home map.
// A project's fields come from its Sanity "domains" field; the slug lists below
// are only a fallback for projects that have not been tagged in the CMS yet.
const DOMAINS = [
  {
    id: 'uav',
    label: { tr: 'Otonom İHA', en: 'UAV' },
    slugs: ['iha-sistemleri', 'dogfight', 'firefly', 'flight-controller-pcb', 'gazebo-simulation'],
    icon: '<rect x="9" y="9" width="6" height="6" rx="1.5"/><path d="M9 9L6 6M15 9l3-3M9 15l-3 3M15 15l3 3"/><circle cx="5" cy="5" r="2.5"/><circle cx="19" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/>'
  },
  {
    id: 'embedded',
    label: { tr: 'Gömülü Sistem', en: 'Embedded' },
    slugs: ['flight-controller-pcb', 'yemek-kart-projesi', 'celik-kubbe', 'nobetci-gnss-parazit-tespit-agi'],
    icon: '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>'
  },
  {
    id: 'electronics',
    label: { tr: 'Elektronik', en: 'Electronics' },
    slugs: ['flight-controller-pcb', 'nobetci-gnss-parazit-tespit-agi', 'yemek-kart-projesi'],
    icon: '<path d="M2 12h4l2-5 3 10 3-10 2 5h6"/>'
  },
  {
    id: 'robotics',
    label: { tr: 'Robotik', en: 'Robotics' },
    slugs: ['astr1', 'celik-kubbe', 'underwater-vehicle'],
    icon: '<path d="M4 20h10M9 20v-4l6-6 4 2"/><circle cx="15" cy="10" r="2"/><path d="M19 12l1.5 3"/>'
  },
  {
    id: 'software',
    label: { tr: 'Yazılım', en: 'Software' },
    slugs: ['web-sitesi', 'yer-istasyonu', 'tom-ai', 'firefly'],
    icon: '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/>'
  },
  {
    id: 'vision',
    label: { tr: 'Görüntü İşleme', en: 'Computer Vision' },
    slugs: ['dogfight', 'underwater-vehicle', 'celik-kubbe'],
    icon: '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'
  }
];

function domainsFor(locale) {
  return DOMAINS.map(d => ({ ...d, label: d.label[locale] || d.label.tr }));
}

// Accepts a project object (preferred) or a slug string.
function domainIdsForSlug(projectOrSlug) {
  if (projectOrSlug && typeof projectOrSlug === 'object') {
    if (Array.isArray(projectOrSlug.domains) && projectOrSlug.domains.length) return projectOrSlug.domains;
    projectOrSlug = projectOrSlug.slug;
  }
  return DOMAINS.filter(d => d.slugs.includes(projectOrSlug)).map(d => d.id);
}

module.exports = { DOMAINS, domainsFor, domainIdsForSlug };
