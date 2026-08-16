# Field dictionary — Food & Treats (one entry row)

## FT-A — Brand

- key: `Brand`
- section: Item Details
- cells: title `A3`, key `A4`, entry `A9`
- required_status: required_when_All_rule

## FT-B — Product Name

- key: `ProductName`
- section: Item Details
- cells: title `B3`, key `B4`, entry `B9`
- required_status: required_when_All_rule

## FT-C — Size

- key: `Size`
- section: Item Details
- cells: title `C3`, key `C4`, entry `C9`
- required_status: conditional_or_optional_see_category_code

## FT-D — Count

- key: `Count`
- section: Item Details
- cells: title `D3`, key `D4`, entry `D9`
- required_status: conditional_or_optional_see_category_code

## FT-E — Chewy Sellable Unit of Measure

- key: `Sellable_UOM`
- section: Item Details
- cells: title `E3`, key `E4`, entry `E9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'SellableUOM', 'resolved_count': 2}

## FT-F — Category Code

- key: `CategoryCode`
- section: Item Details
- cells: title `F3`, key `F4`, entry `F9`
- required_status: required_when_All_rule

## FT-G — Product Type

- key: `ProductType`
- section: Item Details
- cells: title `G3`, key `G4`, entry `G9`
- required_status: required_when_All_rule

## FT-H — Manufacturer Number

- key: `ManuNbr`
- section: Identifying Information
- cells: title `H3`, key `H4`, entry `H9`
- required_status: required_when_All_rule

## FT-I — UPC

- key: `UPC_Each`
- section: Identifying Information
- cells: title `I3`, key `I4`, entry `I9`
- required_status: required_when_All_rule

## FT-J — Should this item be added onto an existing product page?

- key: `Add_ProdPage`
- section: Transitions & Product Line Extensions
- cells: title `J3`, key `J4`, entry `J9`
- required_status: required_when_All_rule

## FT-K — Is this a transition or replacement item?

- key: `Tran_Repl`
- section: Transitions & Product Line Extensions
- cells: title `K3`, key `K4`, entry `K9`
- required_status: required_when_All_rule

## FT-L — Product #

- key: `ProductNum`
- section: FOR CHEWY USE ONLY
- cells: title `L3`, key `L4`, entry `L9`
- required_status: chewy_use_only_do_not_populate

## FT-M — SKU

- key: `SKU`
- section: FOR CHEWY USE ONLY
- cells: title `M3`, key `M4`, entry `M9`
- required_status: chewy_use_only_do_not_populate

## FT-N — Long Description

- key: `LongDesc`
- section: Item Description & Key Benefits
- cells: title `N3`, key `N4`, entry `N9`
- required_status: required_when_All_rule

## FT-O — Key Benefit Bullet 1

- key: `KeyBenefit1`
- section: Item Description & Key Benefits
- cells: title `O3`, key `O4`, entry `O9`
- required_status: required_when_All_rule

## FT-P — Key Benefit Bullet 2

- key: `KeyBenefit2`
- section: Item Description & Key Benefits
- cells: title `P3`, key `P4`, entry `P9`
- required_status: required_when_All_rule

## FT-Q — Key Benefit Bullet 3

- key: `KeyBenefit3`
- section: Item Description & Key Benefits
- cells: title `Q3`, key `Q4`, entry `Q9`
- required_status: required_when_All_rule

## FT-R — Key Benefit Bullet 4

- key: `KeyBenefit4`
- section: Item Description & Key Benefits
- cells: title `R3`, key `R4`, entry `R9`
- required_status: required_when_All_rule

## FT-S — Key Benefit Bullet 5

- key: `KeyBenefit5`
- section: Item Description & Key Benefits
- cells: title `S3`, key `S4`, entry `S9`
- required_status: required_when_All_rule

## FT-T — Pet Type

- key: `PetType`
- section: Item Attribution
- cells: title `T3`, key `T4`, entry `T9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'PetType', 'resolved_count': 6}

## FT-U — Breed Size

- key: `BreedSize`
- section: Item Attribution
- cells: title `U3`, key `U4`, entry `U9`
- required_status: conditional_or_optional_see_category_code
- allowed_values_source: {'kind': 'named_range', 'name': 'BreedSize', 'resolved_count': 7}

## FT-V — Lifestage

- key: `LifeStage`
- section: Item Attribution
- cells: title `V3`, key `V4`, entry `V9`
- required_status: conditional_or_optional_see_category_code
- allowed_values_source: {'kind': 'named_range', 'name': 'Lifestage', 'resolved_count': 8}

## FT-W — Made In

- key: `MadeIn`
- section: Item Attribution
- cells: title `W3`, key `W4`, entry `W9`
- required_status: required_when_All_rule

## FT-X — Sourced From

- key: `SourcedFrom`
- section: Item Attribution
- cells: title `X3`, key `X4`, entry `X9`
- required_status: required_when_All_rule

## FT-Y — Food Form

- key: `FoodForm`
- section: Item Attribution
- cells: title `Y3`, key `Y4`, entry `Y9`
- required_status: conditional_or_optional_see_category_code

## FT-Z — Treat Type

- key: `TreatType`
- section: Item Attribution
- cells: title `Z3`, key `Z4`, entry `Z9`
- required_status: conditional_or_optional_see_category_code
- allowed_values_source: {'kind': 'named_range', 'name': 'TreatType', 'resolved_count': 2}

## FT-AA — Ingredients

- key: `Ingredients`
- section: Item Attribution
- cells: title `AA3`, key `AA4`, entry `AA9`
- required_status: conditional_or_optional_see_category_code

## FT-AB — Guaranteed Analysis

- key: `GuarAnly`
- section: Item Attribution
- cells: title `AB3`, key `AB4`, entry `AB9`
- required_status: conditional_or_optional_see_category_code

## FT-AC — Caloric Content

- key: `CaloricContent`
- section: Item Attribution
- cells: title `AC3`, key `AC4`, entry `AC9`
- required_status: conditional_or_optional_see_category_code

## FT-AD — Feeding Instructions

- key: `FeedingInstr`
- section: Item Attribution
- cells: title `AD3`, key `AD4`, entry `AD9`
- required_status: conditional_or_optional_see_category_code

## FT-AE — Transition Instructions

- key: `TransitionIntru`
- section: Item Attribution
- cells: title `AE3`, key `AE4`, entry `AE9`
- required_status: conditional_or_optional_see_category_code

## FT-AF — Food Flavor (General)

- key: `Flavor_General`
- section: Item Attribution
- cells: title `AF3`, key `AF4`, entry `AF9`
- required_status: conditional_or_optional_see_category_code

## FT-AG — Food Flavor (Specific)

- key: `Flavor_Specific`
- section: Item Attribution
- cells: title `AG3`, key `AG4`, entry `AG9`
- required_status: conditional_or_optional_see_category_code

## FT-AH — Special Diet

- key: `SpecialDiet`
- section: Item Attribution
- cells: title `AH3`, key `AH4`, entry `AH9`
- required_status: conditional_or_optional_see_category_code

## FT-AI — Health Feature

- key: `HealthFeature`
- section: Item Attribution
- cells: title `AI3`, key `AI4`, entry `AI9`
- required_status: conditional_or_optional_see_category_code

## FT-AJ — Dental Features

- key: `Dental Features`
- section: Item Attribution
- cells: title `AJ3`, key `AJ4`, entry `AJ9`
- required_status: conditional_or_optional_see_category_code

## FT-AK — Food Texture  (Wet Food Only)

- key: `FoodTexture`
- section: Item Attribution
- cells: title `AK3`, key `AK4`, entry `AK9`
- required_status: conditional_or_optional_see_category_code
- allowed_values_source: {'kind': 'named_range', 'name': 'FoodTexture', 'resolved_count': 12}

## FT-AL — Packaging Type

- key: `PackagingType`
- section: Item Attribution
- cells: title `AL3`, key `AL4`, entry `AL9`
- required_status: conditional_or_optional_see_category_code
- allowed_values_source: {'kind': 'named_range', 'name': 'PackagingType', 'resolved_count': 6}

## FT-AM — Package Count (canned food)

- key: `PackageCnt`
- section: Item Attribution
- cells: title `AM3`, key `AM4`, entry `AM9`
- required_status: conditional_or_optional_see_category_code

## FT-AN — Treats Package Size

- key: `TreatsPackageSize`
- section: Item Attribution
- cells: title `AN3`, key `AN4`, entry `AN9`
- required_status: conditional_or_optional_see_category_code

## FT-AO — Occasion

- key: `Occasion`
- section: Item Attribution
- cells: title `AO3`, key `AO4`, entry `AO9`
- required_status: conditional_or_optional_see_category_code

## FT-AP — Shelf Life

- key: `ShelfLife`
- section: Item Attribution
- cells: title `AP3`, key `AP4`, entry `AP9`
- required_status: required_when_All_rule

## FT-AQ — Cautions

- key: `Cautions`
- section: Item Attribution
- cells: title `AQ3`, key `AQ4`, entry `AQ9`
- required_status: conditional_or_optional_see_category_code

## FT-AR — Veterinary Oral Health Counil Approved

- key: `VOHC`
- section: Item Attribution
- cells: title `AR3`, key `AR4`, entry `AR9`
- required_status: conditional_or_optional_see_category_code

## FT-AS — Is product on California Pesticide List?

- key: `CaliforniaList`
- section: Item Attribution
- cells: title `AS3`, key `AS4`, entry `AS9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-AT — California Pesticide Registration Number

- key: `CaliforniaReg`
- section: Item Attribution
- cells: title `AT3`, key `AT4`, entry `AT9`
- required_status: conditional_or_optional_see_category_code

## FT-AU — Does the Item Description or product packaging state that this item is biodegradable, degradable, decomposable, compostable, or any statement that implies the item will breakdown?

- key: `Question1`
- section: Product Questions
- cells: title `AU3`, key `AU4`, entry `AU9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-AV — Does this product require a California Proposition 65 Warning?

- key: `Question2`
- section: Product Questions
- cells: title `AV3`, key `AV4`, entry `AV9`
- required_status: required_when_All_rule

## FT-AW — Is this product subject to federal EPA regulation?

- key: `Question3`
- section: Product Questions
- cells: title `AW3`, key `AW4`, entry `AW9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-AX — Is this product subject to state EPA regulation?

- key: `Question4`
- section: Product Questions
- cells: title `AX3`, key `AX4`, entry `AX9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-AY — Is this product restricted or prohibited from sale in any US state(s)?

- key: `Question5`
- section: Product Questions
- cells: title `AY3`, key `AY4`, entry `AY9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-AZ — Does the product packaging or Item Description contain a claim that the product is “organic” or “made with” any organic ingredients?

- key: `Question6`
- section: Product Questions
- cells: title `AZ3`, key `AZ4`, entry `AZ9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-BA — Is this an ingestible or topical product that contains hemp?

- key: `Question7`
- section: Product Questions
- cells: title `BA3`, key `BA4`, entry `BA9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-BB — Does the product contain non-alkaline batteries?

- key: `Question8`
- section: Product Questions
- cells: title `BB3`, key `BB4`, entry `BB9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-BC — Package Length (inches)

- key: `PkgLength`
- section: Packaged Item Dimensions (of the individual unit as the item ships)
- cells: title `BC3`, key `BC4`, entry `BC9`
- required_status: required_when_All_rule

## FT-BD — Package Width (inches)

- key: `PkgWidth`
- section: Packaged Item Dimensions (of the individual unit as the item ships)
- cells: title `BD3`, key `BD4`, entry `BD9`
- required_status: required_when_All_rule

## FT-BE — Package Height (inches)

- key: `PkgHeight`
- section: Packaged Item Dimensions (of the individual unit as the item ships)
- cells: title `BE3`, key `BE4`, entry `BE9`
- required_status: required_when_All_rule

## FT-BF — Package Weight (pounds)

- key: `PkgWeight`
- section: Packaged Item Dimensions (of the individual unit as the item ships)
- cells: title `BF3`, key `BF4`, entry `BF9`
- required_status: required_when_All_rule

## FT-BG — Case Quantity (SELLABLE UNITS)

- key: `CaseQty`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BG3`, key `BG4`, entry `BG9`
- required_status: required_when_All_rule

## FT-BH — Master Case Quantity  (SELLABLE UNITS) - CANNED FOOD

- key: `MasterCaseQty`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BH3`, key `BH4`, entry `BH9`
- required_status: conditional_or_optional_see_category_code

## FT-BI — Layer Quantity (SELLABLE UNITS)

- key: `LayerQty`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BI3`, key `BI4`, entry `BI9`
- required_status: conditional_or_optional_see_category_code

## FT-BJ — Pallet Quantity (SELLABLE UNITS)

- key: `PalletQty`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BJ3`, key `BJ4`, entry `BJ9`
- required_status: conditional_or_optional_see_category_code

## FT-BK — Minimum Order Quantity (per Purchase Unit of Measure)

- key: `MOQ`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BK3`, key `BK4`, entry `BK9`
- required_status: required_when_All_rule

## FT-BL — Order Multiple (per Purchase Unit of Measure)

- key: `OrderMultiple`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BL3`, key `BL4`, entry `BL9`
- required_status: required_when_All_rule

## FT-BM — Purchase Unit of Measure

- key: `PurchaseUOM`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BM3`, key `BM4`, entry `BM9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'PurchaseUOM', 'resolved_count': 3}

## FT-BN — MSRP

- key: `MSRP`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BN3`, key `BN4`, entry `BN9`
- required_status: required_when_All_rule

## FT-BO — MAP

- key: `MAP`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BO3`, key `BO4`, entry `BO9`
- required_status: required_when_All_rule

## FT-BP — Cost  (per Purchase Unit of Measure)

- key: `Cost`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BP3`, key `BP4`, entry `BP9`
- required_status: required_when_All_rule

## FT-BQ — IMU% (Calculated Field)

- key: `IMU`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BQ3`, key `BQ4`, entry `BQ9`
- required_status: conditional_or_optional_see_category_code

## FT-BR — Sellable Units per Purchase Order (Calculated Field)

- key: `Sellable_Units`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BR3`, key `BR4`, entry `BR9`
- required_status: conditional_or_optional_see_category_code

## FT-BS — Is this item ready to ship IMMEDIATELY? If not able to ship today, populate First Ship Date

- key: `ReadyToShip`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BS3`, key `BS4`, entry `BS9`
- required_status: required_when_All_rule
- allowed_values_source: {'kind': 'named_range', 'name': 'yesno', 'resolved_count': 2}

## FT-BT — First Ship Date Please populate if this product is not able to ship today

- key: `FirstShipDate`
- section: Shipping Configurations, Ordering & Pricing Information
- cells: title `BT3`, key `BT4`, entry `BT9`
- required_status: required_when_All_rule

## FT-BU — Vendor Number

- key: `VendorNumber`
- section: CHEWY USE ONLY
- cells: title `BU3`, key `BU4`, entry `BU9`
- required_status: conditional_or_optional_see_category_code

## FT-BV — Short Description

- key: `ShortDesc`
- section: CHEWY USE ONLY
- cells: title `BV3`, key `BV4`, entry `BV9`
- required_status: conditional_or_optional_see_category_code

## FT-BW — OneTimeBuy

- key: `OTB`
- section: CHEWY USE ONLY
- cells: title `BW3`, key `BW4`, entry `BW9`
- required_status: conditional_or_optional_see_category_code

## FT-BX — Dropship

- key: `Dropship`
- section: CHEWY USE ONLY
- cells: title `BX3`, key `BX4`, entry `BX9`
- required_status: conditional_or_optional_see_category_code

## FT-BY — Content Specialist

- key: `ContentSpec`
- section: CHEWY USE ONLY
- cells: title `BY3`, key `BY4`, entry `BY9`
- required_status: conditional_or_optional_see_category_code

## FT-BZ — Freezer Required

- key: `FreezerRequired`
- section: CHEWY USE ONLY
- cells: title `BZ3`, key `BZ4`, entry `BZ9`
- required_status: conditional_or_optional_see_category_code

## FT-CA — Return Not Desired

- key: `ReturnNot`
- section: CHEWY USE ONLY
- cells: title `CA3`, key `CA4`, entry `CA9`
- required_status: conditional_or_optional_see_category_code

## FT-CB — Proposition65

- key: `Proposition65`
- section: CHEWY USE ONLY
- cells: title `CB3`, key `CB4`, entry `CB9`
- required_status: conditional_or_optional_see_category_code

## FT-CC — Setup Initiated

- key: `SetupInit`
- section: CHEWY USE ONLY
- cells: title `CC3`, key `CC4`, entry `CC9`
- required_status: conditional_or_optional_see_category_code
