import { useState } from "react";
import { QRCodeSVG } from "qrcode.react";
import { api } from "./api";

function upiLink({ upiId, name, amount, note }) {
  const params = new URLSearchParams({
    pa: upiId,
    pn: name,
    am: Number(amount).toFixed(2),
    cu: "INR",
    tn: note,
  });
  return `upi://pay?${params.toString()}`;
}

/* Shown on a consumer's UPI order until the farmer confirms the payment. */
export default function UpiPay({ order, onDone }) {
  const farmer = order.order_items[0]?.profiles;
  const [utr, setUtr] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (order.payment_status === "paid") return null;
  if (order.payment_status === "verifying") {
    return (
      <p className="upi-note">
        UPI reference {order.upi_ref} sent. Waiting for {farmer?.full_name || "the farmer"} to confirm the payment.
      </p>
    );
  }
  if (!farmer?.upi_id) {
    return <p className="error">The farmer removed their UPI ID. Please contact them or cancel this order.</p>;
  }

  const link = upiLink({
    upiId: farmer.upi_id,
    name: farmer.full_name,
    amount: order.total_amount,
    note: `AgriFlow order ${order.id.slice(0, 8)}`,
  });

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api(`/orders/${order.id}/upi-ref`, { method: "PUT", body: { upi_ref: utr.trim() } });
      onDone();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="upi-box">
      <div className="upi-qr">
        <QRCodeSVG value={link} size={156} />
      </div>
      <div className="upi-steps">
        <p><strong>Pay Rs. {order.total_amount} by UPI</strong></p>
        <p className="small">To {farmer.full_name} ({farmer.upi_id})</p>
        <p className="small">1. Scan the QR with any UPI app, or on your phone tap the button below.</p>
        <a className="btn upi-open" href={link}>Open UPI app</a>
        <p className="small">2. After paying, enter the 12 digit UPI reference (UTR) from your UPI app.</p>
        <form className="upi-ref" onSubmit={submit}>
          <input
            inputMode="numeric"
            maxLength={12}
            placeholder="12 digit UTR"
            value={utr}
            onChange={(e) => setUtr(e.target.value.replace(/\D/g, ""))}
          />
          <button className="btn" disabled={busy || utr.length !== 12}>
            {busy ? "Sending..." : "I have paid"}
          </button>
        </form>
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
}
