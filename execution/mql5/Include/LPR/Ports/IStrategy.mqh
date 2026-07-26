#ifndef LPR_PORTS_ISTRATEGY_MQH
#define LPR_PORTS_ISTRATEGY_MQH

// Strategy port — interface contract only (M0). Implementation in M7+.

#include <LPR/Core/Types.mqh>

class IStrategy
  {
public:
   virtual bool OnSessionOpen(const LPR_PivotLevel &pivot) = 0;
   virtual bool OnTick(void) = 0;
   virtual void Release(void) = 0;
   virtual ~IStrategy() {}
  };

#endif // LPR_PORTS_ISTRATEGY_MQH
