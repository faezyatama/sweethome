#property copyright "LPR Framework"
#property link      "https://github.com/lpr-framework"
#property version   "1.00"
#property strict

// M0 bootstrap — compilable skeleton only. No trading logic. No OrderSend.

#include <LPR/Core/Version.mqh>

int OnInit()
  {
   Print("LPR EA M0 bootstrap — version ", LPR_FRAMEWORK_VERSION);
   return(INIT_SUCCEEDED);
  }

void OnDeinit(const int reason)
  {
  }

void OnTick()
  {
  }
