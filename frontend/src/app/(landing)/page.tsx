import {
  CommonErrorsSection,
  ApplyingKnowledgeSection,
  EssentialToolsForLearningSection,
  FeedbackStrategiesSection,
  HeroSection,
  CheckSection,
  InvoiceAndPaymentSection,
  KeyConceptsSection,
  WrappingUpSection,
} from "./_components/sections";
import { StickyStackSection } from "./_components/sticky-stack-section";

const LANDING_SECTIONS = [
  { id: "hero", Component: HeroSection },
  { id: "key-concepts", Component: KeyConceptsSection },
  { id: "applying-knowledge", Component: ApplyingKnowledgeSection },
  { id: "common-errors", Component: CommonErrorsSection },
  { id: "essential-tools", Component: EssentialToolsForLearningSection },
  { id: "check", Component: CheckSection },
  { id: "feedback-strategies", Component: FeedbackStrategiesSection },
  { id: "wrapping-up", Component: WrappingUpSection },
  { id: "invoice-payment", Component: InvoiceAndPaymentSection },
] as const;

export default function LandingPage() {
  return (
    <div className="relative">
      {LANDING_SECTIONS.map(({ id, Component }, index) => (
        <StickyStackSection key={id} index={index}>
          <Component />
        </StickyStackSection>
      ))}
    </div>
  );
}
