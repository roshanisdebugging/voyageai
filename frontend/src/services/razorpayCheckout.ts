import type { VerifyPayload } from './billingApi';

const SCRIPT = 'https://checkout.razorpay.com/v1/checkout.js';
let loading: Promise<void> | null = null;

function loadScript(): Promise<void> {
  if ((window as any).Razorpay) return Promise.resolve();
  loading ??= new Promise<void>((resolve, reject) => {
    const script = document.createElement('script');
    script.src = SCRIPT;
    script.onload = () => resolve();
    script.onerror = () => {
      loading = null; // a later tap tries again
      script.remove();
      reject(new Error("Couldn't open the payment window. Check your connection."));
    };
    document.body.appendChild(script);
  });
  return loading;
}

/** Opens Razorpay Checkout for a subscription. Resolves null if the user closes it. */
export async function openCheckout(options: {
  keyId: string;
  subscriptionId: string;
  description: string;
  prefill?: { name?: string; email?: string };
}): Promise<VerifyPayload | null> {
  await loadScript();
  return new Promise((resolve) => {
    const checkout = new (window as any).Razorpay({
      key: options.keyId,
      subscription_id: options.subscriptionId,
      name: 'Cruiser',
      description: options.description,
      prefill: options.prefill,
      theme: { color: '#355F58' },
      handler: (response: VerifyPayload) => resolve(response),
      modal: { ondismiss: () => resolve(null) },
    });
    checkout.open();
  });
}
