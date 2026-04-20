const valueMap: Record<string, string> = {
  accepted: "Kabul edildi",
  rejected: "Reddedildi",
  recommended: "Öneri üretildi",
  gap_reviewed: "Boşluk analizi incelendi",
  gap_analysis_completed: "Boşluk analizi tamamlandı",
  gap_analysis_pending: "Boşluk analizi bekliyor",
  active: "Aktif",
  pilot: "Pilot",
  expanding: "Genişliyor",
  reuse_existing_solution: "Mevcut çözümü yeniden kullan",
  extend_existing_solution: "Mevcut çözümü genişlet",
  collaborate_across_solutions: "Çözümler arası iş birliği",
  collaborate_with_adjacent_solution: "Yakın çözümle iş birliği",
  new_solution_candidate: "Yeni çözüm adayı",
  create_new_solution: "Yeni çözüm oluştur",
  accepted_solution: "Kabul edilen çözüm",
  complementary_candidate: "Tamamlayıcı aday",
  reuse_existing: "Mevcut çözümü yeniden kullan",
  collaborate: "İş birliği",
  extend_existing: "Mevcut çözümü genişlet",
  new_development: "Yeni geliştirme",
  primary: "Birinci tur",
  secondary: "İkinci tur",
  completed: "Tamamlandı",
  qdrant: "Qdrant",
  "in-memory-fallback": "Bellek içi yedek",
  "On-prem": "Şirket içi",
  Cloud: "Bulut",
  Hybrid: "Hibrit",
  "Internal confidential": "Kurum içi gizli",
  "Customer sensitive": "Müşteri hassas verisi",
  "Customer PII": "Müşteri kişisel verisi",
  "Restricted internal documents": "Erişim kısıtlı kurum içi dokümanlar",
  "Restricted internal code": "Erişim kısıtlı kurum içi kod",
  "Highly sensitive financial": "Yüksek hassasiyetli finansal veri",
  RAG: "RAG",
  OCR: "OCR",
  LLM: "LLM",
  workflow: "İş akışı",
  analytics: "Analitik",
  classifier: "Sınıflandırıcı",
  agent: "Ajan",
  scorecard: "Skor kartı",
  "coding assistant": "Kod asistanı",
};

export function localizeValue(value?: string | null): string {
  if (!value) {
    return "";
  }
  return valueMap[value] ?? value.replace(/_/g, " ").replace(/\b\w/g, (match) => match.toLocaleUpperCase("tr-TR"));
}

export function formatDateTime(value?: string | null): string {
  if (!value) {
    return "Henüz indekslenmedi";
  }
  return new Date(value).toLocaleString("tr-TR");
}
