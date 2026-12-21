import {
  CourseScopeSection,
  DemoPreviewSection,
  FaqSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  KeyConceptsSection,
  StudentBenefitsSection,
  TeacherBenefitsSection,
} from "./_components/sections";

export default function LandingPage() {
  return (
    <div>
      <HeroSection />
      <KeyConceptsSection />
      <HowItWorksSection />
      <StudentBenefitsSection />
      <TeacherBenefitsSection />
      <CourseScopeSection />
      <DemoPreviewSection />
      <FaqSection />
      <FinalCtaSection />
    </div>
  );
}
