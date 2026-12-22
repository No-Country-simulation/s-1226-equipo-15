import {
  CommonErrorsSection,
  CourseScopeSection,
  DemoPreviewSection,
  FaqSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  KeyConceptsSection,
  TeacherBenefitsSection,
} from "./_components/sections";

export default function LandingPage() {
  return (
    <div>
      <HeroSection />
      <KeyConceptsSection />
      <HowItWorksSection />
      <CommonErrorsSection />
      <TeacherBenefitsSection />
      <CourseScopeSection />
      <DemoPreviewSection />
      <FaqSection />
      <FinalCtaSection />
    </div>
  );
}
