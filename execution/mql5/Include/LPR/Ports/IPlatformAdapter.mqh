#ifndef LPR_PORTS_IPLATFORM_ADAPTER_MQH
#define LPR_PORTS_IPLATFORM_ADAPTER_MQH

// Platform adapter port — no MT5 Trade API in M0.

class IPlatformAdapter
  {
public:
   virtual bool Connect(void) = 0;
   virtual void Disconnect(void) = 0;
   virtual bool IsConnected(void) const = 0;
   virtual ~IPlatformAdapter() {}
  };

#endif // LPR_PORTS_IPLATFORM_ADAPTER_MQH
