#ifndef LPR_PORTS_IBROKER_ADAPTER_MQH
#define LPR_PORTS_IBROKER_ADAPTER_MQH

// Broker port — one implementation per broker (MT5, IB, cTrader).
// Domain never includes this file.

class IBrokerAdapter
  {
public:
   virtual string BrokerId(void) const = 0;
   virtual bool   PlaceLimit(const double price, const double volume, const int direction) = 0;
   virtual bool   CancelOrder(const ulong ticket) = 0;
   virtual void   Release(void) = 0;
   virtual ~IBrokerAdapter() {}
  };

#endif // LPR_PORTS_IBROKER_ADAPTER_MQH
