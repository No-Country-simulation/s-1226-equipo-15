import {
  CommonErrorsSection,
  CourseScopeSection,
  EssentialToolsForLearningSection,
  FeedbackStrategiesSection,
  HeroSection,
  HowItWorksSection,
  InvoiceAndPaymentSection,
  KeyConceptsSection,
  WrappingUpSection,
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
      <FeedbackStrategiesSection />
      <WrappingUpSection />
      <InvoiceAndPaymentSection />
    </div>
  );
}
