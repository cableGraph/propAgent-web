use serde::{Deserialize, Serialize};
use wasm_bindgen::prelude::*;

#[derive(Serialize, Deserialize)]
pub struct MortgageResult {
    pub monthly_payment: f64,
    pub total_payment: f64,
    pub total_interest: f64,
}

#[wasm_bindgen]
pub fn calculate_mortgage(
    principal: f64,
    annual_rate: f64,
    years: u32,
) -> Result<JsValue, JsValue> {
    let monthly_rate = annual_rate / 100.0 / 12.0;
    let number_of_payments = (years * 12) as f64;

    if monthly_rate == 0.0 {
        let monthly_payment = principal / number_of_payments;
        let total_payment = principal;
        let result = MortgageResult {
            monthly_payment,
            total_payment,
            total_interest: 0.0,
        };
        return Ok(serde_wasm_bindgen::to_value(&result)?);
    }

    let x = (1.0 + monthly_rate).powf(number_of_payments);
    let monthly_payment = (principal * x * monthly_rate) / (x - 1.0);
    let total_payment = monthly_payment * number_of_payments;
    let total_interest = total_payment - principal;

    let result = MortgageResult {
        monthly_payment,
        total_payment,
        total_interest,
    };

    Ok(serde_wasm_bindgen::to_value(&result)?)
}

#[wasm_bindgen]
pub fn score_lead(budget: f64, is_pre_approved: bool, urgency_weeks: u32) -> f64 {
    let mut score = 0.0;

    if budget > 1_000_000.0 {
        score += 40.0;
    } else if budget > 500_000.0 {
        score += 30.0;
    } else {
        score += 20.0;
    }

    if is_pre_approved {
        score += 40.0;
    }

    if urgency_weeks <= 2 {
        score += 20.0;
    } else if urgency_weeks <= 8 {
        score += 10.0;
    }

    score
}
