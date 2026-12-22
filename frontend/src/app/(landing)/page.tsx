import {
  CommonErrorsSection,
  CourseScopeSection,
  DemoPreviewSection,
  EssentialToolsForLearningSection,
  FaqSection,
  FinalCtaSection,
  HeroSection,
  HowItWorksSection,
  KeyConceptsSection,
} from "./_components/sections";

export default function LandingPage() {
  return (
    <div>
      <HeroSection />
      <KeyConceptsSection />
      <HowItWorksSection />
      <CommonErrorsSection />
      <EssentialToolsForLearningSection />
      <CourseScopeSection />
      <DemoPreviewSection />
      <FaqSection />
      <FinalCtaSection />
    </div>
  );
}
