from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import (
    Department,
    GapAnalysisResult,
    IntakeRequest,
    RecommendationCandidate,
    RequestSolutionLink,
    Solution,
    Team,
)


EXACT_TEXT_TRANSLATIONS = {
    "Retail Banking": "Perakende Bankacılık",
    "Technology": "Teknoloji",
    "Lending": "Krediler",
    "Fraud": "Sahtekarlık",
    "Commercial Banking": "Ticari Bankacılık",
    "Operations": "Operasyon",
    "Collections": "Tahsilat",
    "Finance": "Finans",
    "Enterprise Productivity": "Kurumsal Verimlilik",
    "AI Platform": "YZ Platformu",
    "Management Reporting": "Yönetim Raporlama",
    "Compliance": "Uyum",
    "Trade Finance": "Dış Ticaret Finansmanı",
    "Customer Experience": "Müşteri Deneyimi",
    "AML": "AML",
    "Treasury": "Hazine",
    "Contact Center": "Çağrı Merkezi",
    "Payments": "Ödemeler",
    "Bancassurance": "Bankasürans",
    "Enterprise Analytics": "Kurumsal Analitik",
    "Conversational AI Lab": "Konuşmalı YZ Laboratuvarı",
    "Developer Experience Team": "Geliştirici Deneyimi Ekibi",
    "Document Intelligence Squad": "Doküman Zekası Ekibi",
    "Fraud Analytics": "Sahtekarlık Analitiği",
    "Customer Analytics": "Müşteri Analitiği",
    "Service Automation": "Servis Otomasyonu",
    "Agentic Systems Team": "Ajanik Sistemler Ekibi",
    "Automation Factory": "Otomasyon Fabrikası",
    "Productivity AI": "Verimlilik YZ",
    "RegTech Lab": "RegTech Laboratuvarı",
    "Financial Crime AI": "Finansal Suç YZ",
    "Workforce Analytics": "İşgücü Analitiği",
    "Capital Markets Analytics": "Sermaye Piyasaları Analitiği",
    "Quality Analytics": "Kalite Analitiği",
    "Data Platform": "Veri Platformu",
    "Risk Analytics": "Risk Analitiği",
    "Knowledge Management": "Bilgi Yönetimi",
    "Retail Products": "Perakende Ürünleri",
    "Application Security": "Uygulama Güvenliği",
    "Mortgage Operations": "İpotek Operasyonları",
    "Security Operations": "Güvenlik Operasyonları",
    "Commercial Products": "Ticari Ürünler",
    "Employee Support": "Çalışan Desteği",
    "Collections Operations": "Tahsilat Operasyonları",
    "Controlling": "Kontrol ve Raporlama",
    "Branch Performance": "Şube Performansı",
    "CRM Strategy": "CRM Stratejisi",
    "Digital Banking": "Dijital Bankacılık",
    "RAG": "RAG",
    "coding assistant": "kod asistanı",
    "OCR": "OCR",
    "scorecard": "skor kartı",
    "analytics": "analitik",
    "classifier": "sınıflandırıcı",
    "agent": "ajan",
    "workflow": "iş akışı",
    "LLM": "LLM",
    "Grounded answer with cited passages": "Atıflı dayanaklı yanıt",
    "Grounded answer with citations": "Atıflı dayanaklı yanıt",
    "Code suggestions and repo explanations": "Kod önerileri ve repo açıklamaları",
    "Structured extracted fields and confidence scores": "Yapılandırılmış çıkarılmış alanlar ve güven skorları",
    "Fraud risk score with alert reason codes": "Alarm neden kodlarıyla sahtekarlık risk skoru",
    "Customer segment labels and driver features": "Müşteri segment etiketleri ve sürücü özellikler",
    "Intent label with suggested routing queue": "Önerilen yönlendirme kuyruğu ile niyet etiketi",
    "Suggested action plan and compliant response options": "Önerilen aksiyon planı ve uyumlu yanıt seçenekleri",
    "Automated compiled report and distribution log": "Otomatik derlenmiş rapor ve dağıtım kaydı",
    "Structured summary, decisions, and action items": "Yapılandırılmış özet, kararlar ve aksiyonlar",
    "Managed internal LLM hosting capability": "Yönetilen kurum içi LLM barındırma yeteneği",
    "Scorecard view with trend indicators": "Trend göstergeli skor kartı görünümü",
    "Compliance flags, citations, and revision suggestions": "Uyum uyarıları, atıflar ve revizyon önerileri",
    "Document class and workflow path": "Doküman sınıfı ve iş akışı rotası",
    "Complaint themes and driver dashboard": "Şikayet temaları ve sürücü gösterge paneli",
    "Draft narrative with traceable evidence references": "İzlenebilir kanıt referanslarıyla taslak anlatı",
    "Forecasted staffing demand curve": "Tahminlenen kadro ihtiyacı eğrisi",
    "Next-step recommendation and missing-item checklist": "Sonraki adım önerisi ve eksik öğe kontrol listesi",
    "Narrative commentary draft": "Anlatı yorum taslağı",
    "Compliance score and review flags": "Uyum skoru ve inceleme bayrakları",
    "Renewal task orchestration and reminder trail": "Yenileme görev orkestrasyonu ve hatırlatma izi",
    "Guided troubleshooting answer with linked evidence": "Bağlantılı kanıtlarla yönlendirilmiş sorun giderme yanıtı",
    "SQL draft and recommended dashboard assets": "SQL taslağı ve önerilen pano varlıkları",
    "Risk score and recommended review lane": "Risk skoru ve önerilen inceleme hattı",
    "Reviewer brief and missing-info checklist": "İnceleyici özeti ve eksik bilgi kontrol listesi",
    "Churn propensity score and retention segment": "Terk olasılığı skoru ve elde tutma segmenti",
    "Structured extracted fields": "Yapılandırılmış çıkarılmış alanlar",
    "Workflow orchestration": "İş akışı orkestrasyonu",
    "Reviewer brief": "İnceleyici özeti",
    "Theme dashboard": "Tema gösterge paneli",
    "Complaint theme dashboard": "Şikayet tema gösterge paneli",
    "Suggested action plan": "Önerilen aksiyon planı",
    "Automated report pack": "Otomatik rapor paketi",
    "Extracted fields and missing-item checklist": "Çıkarılmış alanlar ve eksik öğe kontrol listesi",
    "On-prem": "Şirket içi",
    "Cloud": "Bulut",
    "Hybrid": "Hibrit",
    "Internal confidential": "Kurum içi gizli",
    "Customer sensitive": "Müşteri hassas verisi",
    "Customer PII": "Müşteri kişisel verisi",
    "Restricted internal documents": "Erişim kısıtlı kurum içi dokümanlar",
    "Restricted internal code": "Erişim kısıtlı kurum içi kod",
    "Highly sensitive financial": "Yüksek hassasiyetli finansal veri",
    "active": "aktif",
    "pilot": "pilot",
    "expanding": "genişliyor",
    "accepted": "kabul_edildi",
    "rejected": "reddedildi",
    "recommended": "onerildi",
    "gap_analysis_completed": "bosluk_analizi_tamamlandi",
    "gap_analysis_pending": "bosluk_analizi_bekliyor",
    "gap_reviewed": "bosluk_analizi_incelendi",
    "Branch Knowledge Navigator": "Şube Bilgi Rehberi",
    "Developer Copilot Sandbox": "Geliştirici Copilot Kum Havuzu",
    "Mortgage Pack OCR Extractor": "İpotek Dosyası OCR Çıkarıcısı",
    "Real-Time Card Fraud Sentinel": "Gerçek Zamanlı Kart Sahtekarlığı Gözcüsü",
    "SME Customer Segmentation Engine": "KOBİ Müşteri Segmentasyon Motoru",
    "Support Ticket Intent Router": "Destek Talebi Niyet Yönlendiricisi",
    "Collections Outreach Assistant": "Tahsilat İletişim Asistanı",
    "n8n Finance Reporting Flow": "n8n Finans Raporlama Akışı",
    "Meeting Brief Summarizer": "Toplantı Brif Özeti Oluşturucu",
    "On-Prem LLM Deployment Kit": "Şirket İçi LLM Dağıtım Kiti",
    "Executive Scorecard Builder": "Yönetici Skor Kartı Oluşturucu",
    "Policy Compliance Reviewer": "Politika Uyum İnceleyicisi",
    "Trade Finance Document Classifier": "Dış Ticaret Finansmanı Doküman Sınıflandırıcısı",
    "Voice of Customer Complaint Miner": "Müşteri Sesi Şikayet Madencisi",
    "AML Narrative Draft Assistant": "AML Anlatı Taslak Asistanı",
    "Branch Staffing Forecast": "Şube Kadro Tahmini",
    "Loan Application Triage Agent": "Kredi Başvurusu Önceliklendirme Ajanı",
    "Treasury Market Commentary Generator": "Hazine Piyasa Yorum Üreticisi",
    "Call Center QA Reviewer": "Çağrı Merkezi Kalite İnceleyicisi",
    "KYC Renewal Coordinator": "KYC Yenileme Koordinatörü",
    "ATM Incident Insight Hub": "ATM Olay İçgörü Merkezi",
    "BI Query Copilot": "BI Sorgu Copilot'u",
    "Merchant Onboarding Risk Screener": "Üye İşyeri Onboarding Risk Tarayıcısı",
    "Claims Document Summarizer": "Hasar Dokümanı Özetleyicisi",
    "Retail Churn Early Warning": "Perakende Churn Erken Uyarı",
    "Helps branch and call-center staff retrieve internal policy, fee, and product guidance without opening multiple knowledge portals.": "Şube ve çağrı merkezi çalışanlarının birden fazla bilgi portalı açmadan kurum içi politika, ücret ve ürün bilgisini bulmasına yardımcı olur.",
    "Provides secure code generation, test drafting, and repository Q&A inside controlled engineering environments.": "Kontrollü mühendislik ortamlarında güvenli kod üretimi, test taslağı ve depo soru-cevap desteği sunar.",
    "Extracts key entities and tables from scanned mortgage application packs and normalizes them for downstream review.": "Taranmış ipotek başvuru paketlerinden temel varlık ve tabloları çıkarır, sonraki inceleme için normalize eder.",
    "Scores card transactions for fraud risk and routes suspicious events into analyst queues with explainable features.": "Kart işlemlerini sahtekarlık riski açısından skorlar ve şüpheli olayları açıklanabilir özelliklerle analist kuyruklarına yönlendirir.",
    "Segments small and medium enterprise customers for campaign planning, portfolio strategy, and relationship manager prioritization.": "KOBİ müşterilerini kampanya planlama, portföy stratejisi ve müşteri temsilcisi önceliklendirmesi için segmente eder.",
    "Classifies internal service tickets and suggests routing queues, urgency, and known resolution articles.": "Kurum içi servis taleplerini sınıflandırır; yönlendirme kuyruğu, öncelik ve bilinen çözüm makaleleri önerir.",
    "Guides collections agents through next-best actions using customer history, approved scripts, and hardship policy rules.": "Tahsilat temsilcilerini müşteri geçmişi, onaylı konuşma metinleri ve zorluk politikalarıyla en uygun sonraki adımlara yönlendirir.",
    "Automates the weekly gathering, validation, and distribution of recurring finance and branch performance reports.": "Tekrarlayan finans ve şube performans raporlarının haftalık toplanmasını, doğrulanmasını ve dağıtımını otomatikleştirir.",
    "Summarizes lengthy meeting transcripts into action-focused briefs for product, risk, and operations teams.": "Uzun toplantı transkriptlerini ürün, risk ve operasyon ekipleri için aksiyon odaklı özetlere dönüştürür.",
    "Provides reusable guardrails, inference gateways, and observability for deploying open-weight LLM workloads inside bank infrastructure.": "Banka altyapısında açık ağırlıklı LLM iş yüklerini devreye almak için yeniden kullanılabilir korkuluklar, çıkarım ağ geçitleri ve gözlemlenebilirlik sağlar.",
    "Creates executive-level scorecards that combine commercial, risk, and service KPIs with narrative commentary.": "Ticari, risk ve servis KPI'larını anlatı yorumlarıyla birleştiren yönetici seviyesinde skor kartları oluşturur.",
    "Checks draft procedures and customer communication templates against internal policy and regulatory guidance.": "Taslak prosedürleri ve müşteri iletişim şablonlarını kurum içi politika ve regülasyon rehberleriyle karşılaştırır.",
    "Categorizes trade finance documents and predicts required workflow path before manual review.": "Dış ticaret finansmanı dokümanlarını kategorize eder ve manuel inceleme öncesinde gerekli iş akışı rotasını tahmin eder.",
    "Clusters complaint narratives, extracts themes, and highlights root causes for customer-experience teams.": "Şikayet anlatılarını kümeler, temaları çıkarır ve müşteri deneyimi ekipleri için kök nedenleri öne çıkarır.",
    "Drafts suspicious activity investigation narratives using case facts, analyst notes, and approved wording templates.": "Vaka gerçekleri, analist notları ve onaylı ifade şablonlarıyla şüpheli işlem inceleme anlatıları taslaklar.",
    "Forecasts branch staffing demand using footfall, transaction patterns, seasonality, and campaign calendars.": "Şube kadro ihtiyacını ziyaret yoğunluğu, işlem desenleri, sezonsallık ve kampanya takvimlerine göre tahmin eder.",
    "Reviews consumer loan applications, gathers missing information prompts, and recommends the next workflow step for operations.": "Bireysel kredi başvurularını inceler, eksik bilgi uyarılarını toplar ve operasyon için sonraki iş akışı adımını önerir.",
    "Transforms treasury market data and analyst bullet points into daily commentary drafts for relationship teams.": "Hazine piyasa verilerini ve analist maddelerini müşteri ilişkileri ekipleri için günlük yorum taslaklarına dönüştürür.",
    "Scores call transcripts for QA checklist compliance and flags calls needing supervisor review.": "Çağrı transkriptlerini kalite kontrol listesine göre skorlar ve yönetici incelemesi gereken çağrıları işaretler.",
    "Coordinates KYC renewal reminders, document collection nudges, and analyst workload balancing.": "KYC yenileme hatırlatmalarını, doküman toplama yönlendirmelerini ve analist iş yükü dengesini koordine eder.",
    "Combines incident tickets, maintenance manuals, and telemetry notes to help field teams resolve ATM incidents faster.": "Saha ekiplerinin ATM olaylarını daha hızlı çözebilmesi için olay taleplerini, bakım kılavuzlarını ve telemetri notlarını birleştirir.",
    "Converts plain-language analytics questions into governed SQL and dashboard suggestions for internal analysts.": "Doğal dille sorulan analitik soruları, kurum standartlarına uygun SQL ve pano önerilerine dönüştürür.",
    "Scores new merchant applications for onboarding risk using financial, behavioral, and sanction-screen features.": "Yeni üye işyeri başvurularını finansal, davranışsal ve yaptırım taraması özellikleriyle onboarding riski açısından skorlar.",
    "Summarizes long internal insurance claim packets into concise reviewer briefs with missing-data callouts.": "Uzun sigorta hasar paketlerini, eksik veri uyarıları içeren kısa inceleyici özetlerine dönüştürür.",
    "Predicts likely churn among retail customers and surfaces retention triggers to campaign teams.": "Perakende müşterilerde olası terk riskini tahmin eder ve kampanya ekiplerine elde tutma tetikleyicilerini sunar.",
    "Automate branch policy question handling": "Şube politika sorularını otomatikleştir",
    "Need OCR for trade finance packs": "Dış ticaret finansmanı paketleri için OCR gerekiyor",
    "Collections next-best-action assistant": "Tahsilat için en uygun sonraki adım asistanı",
    "KYC reminder automation for expiring files": "Süresi dolan dosyalar için KYC hatırlatma otomasyonu",
    "Complaint theme analysis": "Şikayet tema analizi",
    "Summarize insurance claim packs": "Sigorta hasar paketlerini özetle",
    "On-prem assistant hosting capability": "Şirket içi asistan barındırma yeteneği",
    "Fraud alert prioritization for merchants": "Üye işyerleri için sahtekarlık uyarısı önceliklendirme",
    "Analyst SQL copilot": "Analist SQL copilot'u",
    "Mortgage intake extraction with checklisting": "İpotek başvurusu için çıkarım ve kontrol listesi",
    "Branch fee-policy assistant for contact center": "Çağrı merkezi için şube ücret-politika asistanı",
    "Weekly branch performance reporting automation": "Haftalık şube performans raporlama otomasyonu",
    "Complaint root-cause mining for mobile channel": "Mobil kanal için şikayet kök neden madenciliği",
    "Branch staff need a secure assistant that answers policy and fee questions with cited document references.": "Şube çalışanlarının, politika ve ücret sorularını doküman atıflarıyla yanıtlayan güvenli bir asistana ihtiyacı var.",
    "Trade finance operations want to extract fields from scanned trade documents and route them into the correct workflow.": "Dış ticaret finansmanı operasyonları, taranmış ticaret dokümanlarından alan çıkarmak ve bunları doğru iş akışına yönlendirmek istiyor.",
    "Collections agents need a guided assistant that recommends compliant next actions during calls and references hardship policy.": "Tahsilat temsilcileri, görüşme sırasında uyumlu sonraki adımları öneren ve zorluk politikasına referans veren yönlendirmeli bir asistana ihtiyaç duyuyor.",
    "Compliance wants an automated reminder and task coordination flow for KYC renewals and missing documents.": "Uyum ekibi, KYC yenilemeleri ve eksik dokümanlar için otomatik hatırlatma ve görev koordinasyon akışı istiyor.",
    "Customer experience teams want to mine complaints and NPS comments to spot recurring root causes.": "Müşteri deneyimi ekipleri, tekrar eden kök nedenleri görmek için şikayetleri ve NPS yorumlarını analiz etmek istiyor.",
    "Claims operations need summaries of long claim packets plus missing information checklists for reviewers.": "Hasar operasyonları, uzun hasar paketleri için özetler ve inceleyiciler için eksik bilgi kontrol listeleri istiyor.",
    "The AI lab needs a reusable on-prem deployment stack for open models, gateways, and observability for future assistants.": "YZ laboratuvarı, gelecekteki asistanlar için açık modelleri, ağ geçitlerini ve gözlemlenebilirliği destekleyen yeniden kullanılabilir şirket içi bir dağıtım yığınına ihtiyaç duyuyor.",
    "Payments risk needs a scoring solution for merchant onboarding risk with review-lane recommendations.": "Ödemeler risk ekibi, üye işyeri onboarding riski için inceleme hattı önerileri sunan bir skorlama çözümüne ihtiyaç duyuyor.",
    "Finance analysts want a natural-language assistant that generates governed SQL and points them to reusable dashboards.": "Finans analistleri, kurum standartlarına uygun SQL üreten ve onları yeniden kullanılabilir panolara yönlendiren doğal dil bir asistana ihtiyaç duyuyor.",
    "Mortgage operations need OCR extraction plus a missing-document checklist before applications go to underwriting.": "İpotek operasyonları, başvurular underwriting'e gitmeden önce OCR çıkarımı ve eksik doküman kontrol listesi istiyor.",
    "Contact center teams needed a faster way to answer fee and policy questions with citations.": "Çağrı merkezi ekipleri, ücret ve politika sorularını atıflarla daha hızlı yanıtlayacak bir çözüme ihtiyaç duydu.",
    "Finance wanted to automate collection of spreadsheet extracts and send a weekly compiled pack.": "Finans ekibi, tablo çıktılarının toplanmasını otomatikleştirip haftalık derlenmiş bir paket göndermek istedi.",
    "Digital banking wanted clustering of complaint narratives focused on app-related issues.": "Dijital bankacılık ekibi, uygulama kaynaklı sorunlara odaklanan şikayet anlatılarının kümelenmesini istedi.",
    "reduce handle time": "işlem süresini azalt",
    "save analyst hours": "analist saatlerinden tasarruf et",
    "identify mobile pain points faster": "mobil kanal sorun noktalarını daha hızlı tespit et",
    "reduce average handling time, increase first-contact resolution": "ortalama işlem süresini azalt, ilk temasta çözüm oranını artır",
    "reduce manual review time": "manuel inceleme süresini azalt",
    "reduce handle time, improve promise-to-pay conversion": "görüşme süresini azalt, ödeme sözü dönüşümünü iyileştir",
    "increase completion rate, reduce overdue renewals": "tamamlama oranını artır, geciken yenilemeleri azalt",
    "identify root causes faster": "kök nedenleri daha hızlı tespit et",
    "reduce review time": "inceleme süresini azalt",
    "reduce time to deploy pilot models": "pilot modelleri devreye alma süresini azalt",
    "improve high-risk capture, reduce approval cycle time": "yüksek risk yakalama oranını artır, onay çevrim süresini azalt",
    "save analyst time": "analist zamanından tasarruf et",
    "increase straight-through processing": "doğrudan işleme oranını artır",
}

PHRASE_REPLACEMENTS = [
    ("Request linked to accepted solution and inventory enriched.", "Talep kabul edilen çözüme bağlandı ve envanter zenginleştirildi."),
    ("Missing capability captured and second-pass recommendation run completed.", "Eksik yetkinlik kaydedildi ve ikinci tur öneri çalıştırması tamamlandı."),
    ("Recommendation or request not found", "Öneri veya talep bulunamadı"),
    ("Request not found", "Talep bulunamadı"),
    ("Recommendation run not found", "Öneri çalıştırması bulunamadı"),
    ("Solution not found", "Çözüm bulunamadı"),
    ("Gap analysis not found", "Boşluk analizi bulunamadı"),
    ("Request or primary recommendation not found", "Talep veya birincil öneri bulunamadı"),
    ("Feedback already exists for this request", "Bu talep için zaten geri bildirim mevcut"),
    (" is recommended because it performs strongly on ", ", şu alanlarda güçlü performans gösterdiği için öneriliyor: "),
    (" Current suggested action: ", " Güncel önerilen aksiyon: "),
    ("A second-pass candidate directly covers the missing capability strongly enough to recommend reuse.", "İkinci turdaki aday, eksik yetkinliği yeniden kullanım önerecek kadar güçlü biçimde karşılıyor."),
    ("The original solution covers the base need, and a second solution can complement the missing capability.", "İlk çözüm temel ihtiyacı karşılıyor; ikinci bir çözüm de eksik yetkinliği tamamlayabiliyor."),
    ("The primary solution remains close to the request and the missing capability looks narrow enough for extension.", "Birincil çözüm talebe yakın kalıyor ve eksik yetkinlik genişletme ile kapatılabilecek kadar sınırlı görünüyor."),
    ("Neither the original solution nor second-pass candidates provide sufficient coverage, so new development is recommended.", "Ne ilk çözüm ne de ikinci tur adaylar yeterli kapsam sağlıyor; bu nedenle yeni geliştirme öneriliyor."),
    ("semantic similarity", "anlamsal benzerlik"),
    ("output compatibility", "çıktı uyumu"),
    ("data source overlap", "veri kaynağı örtüşmesi"),
    ("deployment fit", "kurulum uyumu"),
    ("sensitivity fit", "hassasiyet uyumu"),
    ("department fit", "departman uyumu"),
    ("reuse existing solution", "mevcut çözümü yeniden kullan"),
    ("extend existing solution", "mevcut çözümü genişlet"),
    ("collaborate across solutions", "çözümler arasında iş birliği yap"),
    ("collaborate with adjacent solution", "yakın çözümle iş birliği yap"),
    ("create new solution", "yeni çözüm oluştur"),
    ("Internal policy Q&A for branch network", "Şube ağı için kurum içi politika soru-cevap desteği"),
    ("Fee change communication support", "Ücret değişikliği iletişim desteği"),
]


def translate_text(value: str) -> str:
    translated = EXACT_TEXT_TRANSLATIONS.get(value, value)
    for source, target in PHRASE_REPLACEMENTS:
        translated = translated.replace(source, target)
    return translated


def localize_value(value: Any) -> Any:
    if isinstance(value, str):
        return translate_text(value)
    if isinstance(value, list):
        return [localize_value(item) for item in value]
    if isinstance(value, dict):
        return {key: localize_value(item) for key, item in value.items()}
    return value


def localize_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: localize_value(value) for key, value in payload.items()}


def _update_text_fields(entity: Any, field_names: Iterable[str]) -> bool:
    changed = False
    for field_name in field_names:
        current_value = getattr(entity, field_name)
        localized_value = localize_value(current_value)
        if localized_value != current_value:
            setattr(entity, field_name, localized_value)
            changed = True
    return changed


class LocalizationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def localize_demo_content(self) -> bool:
        changed = False

        for department in self.db.scalars(select(Department)).all():
            localized_name = translate_text(department.name)
            existing_department = self.db.scalar(select(Department).where(Department.name == localized_name))
            if localized_name != department.name and (existing_department is None or existing_department.id == department.id):
                department.name = localized_name
                changed = True
            localized_description = translate_text(department.description)
            if localized_description != department.description:
                department.description = localized_description
                changed = True

        for team in self.db.scalars(select(Team)).all():
            localized_name = translate_text(team.name)
            existing_team = self.db.scalar(select(Team).where(Team.name == localized_name))
            if localized_name != team.name and (existing_team is None or existing_team.id == team.id):
                team.name = localized_name
                changed = True
            localized_description = translate_text(team.description)
            if localized_description != team.description:
                team.description = localized_description
                changed = True

        solution_fields = [
            "solution_name",
            "solution_type",
            "business_problem_solved",
            "usage_domain_or_department",
            "owner_team",
            "collaborating_teams",
            "input_data_sources",
            "output_type",
            "infrastructure_requirements",
            "deployment_type",
            "regulation_or_data_sensitivity",
            "success_metrics",
            "active_use_cases",
            "historical_requests_served",
            "external_services_used",
            "databases_or_systems_connected",
            "created_for_request_summary",
            "status",
        ]
        for solution in self.db.scalars(select(Solution)).all():
            changed = _update_text_fields(solution, solution_fields) or changed

        request_fields = [
            "request_title",
            "request_description",
            "department_or_domain",
            "expected_output",
            "input_data_sources",
            "deployment_preference",
            "sensitivity_requirement",
            "business_objective",
            "known_similar_solution",
            "status",
        ]
        for request in self.db.scalars(select(IntakeRequest)).all():
            changed = _update_text_fields(request, request_fields) or changed

        for candidate in self.db.scalars(select(RecommendationCandidate)).all():
            changed = _update_text_fields(candidate, ["explanation"]) or changed

        for gap_analysis in self.db.scalars(select(GapAnalysisResult)).all():
            changed = _update_text_fields(gap_analysis, ["missing_capability_text", "missing_capability_profile_text", "rationale"]) or changed

        for link in self.db.scalars(select(RequestSolutionLink)).all():
            changed = _update_text_fields(link, ["notes"]) or changed

        if changed:
            self.db.commit()

        return changed
