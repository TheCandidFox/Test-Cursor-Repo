Attribute VB_Name = "Validation"
Sub ValidationCheck()

Dim wb1 As Workbook
Dim ws1, ws2, ws3 As Worksheet
Dim col, lng_EndRow, lng_EndRow_val As Long
Dim intError_Total, intError_Cell As Integer
Dim r As Variant
Dim kb, val As Range
Dim strVal, strError As String
Dim tblVal_Int As ListObject, tblRow_Int As ListRow
Dim tblVal_Ext As ListObject, tblRow_Ext As ListRow
Dim strCategoryCode As String
Dim rngValidate, rngCategoryCode As Range

Dim StartTime As Double
Dim SecondsElapsed As Double

Application.ScreenUpdating = False
Application.Calculation = xlCalculationManual
Application.EnableEvents = False
Application.DisplayStatusBar = False

Set wb = ActiveWorkbook
    Set ws1 = wb.Worksheets(Range("rngSubCategory").Value)
    Set ws2 = wb.Worksheets("Validation_Internal")
        Set tblVal_Int = ws2.ListObjects("tbl_validation_int")
    Set ws3 = wb.Worksheets("Validation Recap")
        Set tblVal_Ext = ws3.ListObjects("tbl_validation_ext")

'Currently, this is unavailable for RX Pharmacy so exit
    If Left(ws1.CodeName, 2) = "RX" Then
        MsgBox "The validation logic is not currently applicable to the RX-Pharmacy form.  We apologize for any inconvenience.", vbOKOnly, "Validation Check"
        Exit Sub
    Else
        MsgBox "Please note, the validation logic may take up to a couple minutes to process depending on the number of items you are adding.  Thank you for your patience!", vbOKCancel, "Validation Check"
    End If

    StartTime = Timer

'Error handling:  if something breaks, just skip to the end
    On Error GoTo Exit_Validation

'Declare some basic info
ws1.Activate
    lng_EndRow = ws1.Cells(ws1.Rows.Count, 1).End(xlUp).Row
    intError_Total = 0
    strVal = ""
    
ws2.Visible = xlSheetVisible

'Clear out your existing Validation Recap records

With tblVal_Ext.DataBodyRange
    If .Rows.Count > 1 Then .Offset(1, 0).Resize(.Rows.Count - 1, .Columns.Count).Rows.Delete
    .Rows(1).ClearContents
End With

'Define your range to check
lc = ws1.Cells(4, ws1.Columns.Count).End(xlToLeft).Column
Set rngValidate = ws1.Range(ws1.Cells(4, 1), ws1.Cells(4, lc))

For Each cell In rngValidate.Cells
    If ws1.Cells(4, cell.Column).Value = "CategoryCode" Then
        Set rngCategoryCode = ws1.Range(ws1.Cells(4, cell.Column), ws1.Cells(4, cell.Column))
        Exit For
    End If
Next cell

'Loop through all of the fields in the form
For Each val In rngValidate.Cells

    'Declare some basic info
    col = val.Column
    
    'Does this value need to be validated?
    For Each tblRow_Int In tblVal_Int.ListRows
        If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Short Desc", LookAt:=xlWhole).Column) = val Then
        
            'Value was found, so now check for each row
            For r = 5 To lng_EndRow
    
                'Find out what your Category Code is for this record
                strCategoryCode = ws1.Cells(r, rngCategoryCode.Column).Value
    
                'Is this for a valid Category Code?
                If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Category Code", LookAt:=xlWhole).Column) = strCategoryCode Or _
                    tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Category Code", LookAt:=xlWhole).Column) = "All" Then
                    
                    'Declare some basic info
                    strVal = ws1.Cells(r, col).Value
                    intError_Cell = 0
                    
                    'Check Required Status
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Required Status", LookAt:=xlWhole).Column) = True Then
                        If Len(strVal) = 0 Then
                            'Ignore UPC Case if Sellable UOM is Each
                            If ws1.Cells(r, rngValidate.Find("Sellable_UOM", LookAt:=xlWhole).Column).Value = "Each" And val = "UPC_Case" Then
                                'Fine to Skip
                            
                            'Ignore California Pesticide Registration Number unless California List is Yes
                            ElseIf ws1.Cells(r, rngValidate.Find("CaliforniaList", LookAt:=xlWhole).Column).Value = "no" And val = "CaliforniaReg" Then
                                'Fine to Skip
                            
                            'Fully required:  Flag
                            Else
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Required Field:  Missing"
                                    End With
                            End If
                        End If
                    End If
                    
                    'Check Required Value
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Restricted Value", LookAt:=xlWhole).Column) = True Then
                        If ws1.Cells(r, col).Validation.Value = False Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Restricted Value:  Input Not Acceptable"
                                    End With
                        End If
                    End If
                    
                    'Check Capitalization
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Capitalization", LookAt:=xlWhole).Column) = True Then
                        If Left(strVal, 1) <> UCase(Left(strVal, 1)) Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Grammar:  Missing Capitalization"
                                    End With
                        End If
                    End If
                    
                    'Check Punctualization
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Punctualization", LookAt:=xlWhole).Column) = True Then
                        If Right(strVal, 1) <> "." And Right(strVal, 1) <> "!" Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Grammar:  Missing Punctualization"
                                    End With
                        End If
                    End If
                    
                    'Check Character Limits
                    '''Minimum
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Min", LookAt:=xlWhole).Column) <> "" Then
                        If Len(strVal) < tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Min", LookAt:=xlWhole).Column) Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Character Length:  Minimum Not Met (" & tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Min", LookAt:=xlWhole).Column) & ")"
                                    End With
                        End If
                    End If
                    
                    '''Maximum
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Max", LookAt:=xlWhole).Column) <> "" Then
                        If Len(strVal) > tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Max", LookAt:=xlWhole).Column) Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Character Length:  Maximum Exceeded (" & tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Character Length - Max", LookAt:=xlWhole).Column) & ")"
                                    End With
                        End If
                    End If
                    
                    'Avoid Duplicates
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Avoid Duplicates", LookAt:=xlWhole).Column) = True Then
                        For dupeRow = 5 To lng_EndRow
                            If ws1.Cells(dupeRow, col).Value = strVal And dupeRow <> r Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Duplicate:  Duplicate Value Found"
                                    End With
                                'Exit For
                            End If
                        Next dupeRow
                    End If
                    
                    'Dimensions (Length, Height, Width, Weight)
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Max Dimensions", LookAt:=xlWhole).Column) <> "" Then
                        If strVal > tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Max Dimensions", LookAt:=xlWhole).Column) Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Dimensions:  Input Exceeds Max Recommended Value"
                                    End With
                        End If
                    End If
                    
                    'Case Metric Validation
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Case Validation", LookAt:=xlWhole).Column) = True Then
                        If ws1.Cells(r, rngValidate.Find("PurchaseUOM", LookAt:=xlWhole).Column) = "Case" Then
                            '''Case Qty = MOQ
                            If ws1.Cells(r, rngValidate.Find("CaseQty", LookAt:=xlWhole).Column).Value = ws1.Cells(r, rngValidate.Find("MOQ", LookAt:=xlWhole).Column).Value Then
                                ws1.Cells(r, rngValidate.Find("CaseQty", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                ws1.Cells(r, rngValidate.Find("MOQ", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Case Validation:  Case Qty should not equal Minimum Order Qty"
                                    End With
                            End If
                            
                            '''Case Qty = Order Multiple
                            If ws1.Cells(r, rngValidate.Find("CaseQty", LookAt:=xlWhole).Column).Value = ws1.Cells(r, rngValidate.Find("OrderMultiple", LookAt:=xlWhole).Column).Value Then
                                ws1.Cells(r, rngValidate.Find("CaseQty", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                ws1.Cells(r, rngValidate.Find("OrderMultiple", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Case Validation:  Case Qty should not equal Order Multiple"
                                    End With
                            End If
                            
                            '''Layer Qty = Order Multiple
                            If ws1.Cells(r, rngValidate.Find("LayerQty", LookAt:=xlWhole).Column).Value = ws1.Cells(r, rngValidate.Find("OrderMultiple", LookAt:=xlWhole).Column).Value Then
                                ws1.Cells(r, rngValidate.Find("LayerQty", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                ws1.Cells(r, rngValidate.Find("OrderMultiple", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Case Validation:  Layer Qty should not equal Order Multiple"
                                    End With
                            End If
                            
                            '''Layer Qty = MOQ
                            If ws1.Cells(r, rngValidate.Find("PurchaseUOM", LookAt:=xlWhole).Column) = "Case" Or ws1.Cells(r, rngValidate.Find("PurchaseUOM", LookAt:=xlWhole).Column) = "Master Case" Then
                                If ws1.Cells(r, rngValidate.Find("LayerQty", LookAt:=xlWhole).Column).Value = ws1.Cells(r, rngValidate.Find("MOQ", LookAt:=xlWhole).Column).Value Then
                                    ws1.Cells(r, rngValidate.Find("LayerQty", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                    ws1.Cells(r, rngValidate.Find("MOQ", LookAt:=xlWhole).Column).Interior.ColorIndex = 6
                                    intError_Total = intError_Total + 1
                                    
                                    lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                        With ws3
                                            .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                            .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                            .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Case Validation:  Layer Qty should not equal Minimum Order Qty"
                                        End With
                                End If
                            End If
                        End If
                    End If
                    
                    'Max Dimensions
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Max Dimensions", LookAt:=xlWhole).Column) <> "" Then
                        If strVal > tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("Max Dimensions", LookAt:=xlWhole).Column) Then
                                ws1.Cells(r, col).Interior.ColorIndex = 6
                                intError_Total = intError_Total + 1
                                intError_Cell = intError_Cell + 1
                                
                                lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                    With ws3
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                        .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "Dimensions:  Input Exceeds Max Recommended Value"
                                    End With
                        End If
                    End If
                    
                    'UPC Check Digit
                    If tblRow_Int.Range(tblVal_Int.HeaderRowRange.Cells.Find("UPC Check Digit", LookAt:=xlWhole).Column) = True Then
                        intCheckDigit = 0
                        
                        'Identify whether you need a length adjustment or not (for when there are leading zeros)
                        intLenAdjUPC = 0
                            If Len(strVal) < 12 Then
                                intLenAdjUPC = 12 - Len(strVal)
                                
                                For adj = 1 To intLenAdjUPC
                                    strVal = "0" & strVal
                                Next adj
                            End If
                        intLenUPC = Len(strVal) - 1

                        'For each digit in your UPC
                        For char = 1 To intLenUPC
                        
                            'Set your multiplier
                            If char Mod 2 = 0 Then
                                intMultiplier = 1
                            Else
                                intMultiplier = 3
                            End If
                           
                            'Get your Check Digit Score
                            intCheckDigit = intCheckDigit + (Right(Left(strVal, char), 1) * intMultiplier)
                            
                        Next char
                        
                        'Find out what your Check Digit should be
                        intCheckRound = Int(intCheckDigit / 10) * 10 + 10
                            If intCheckRound - intCheckDigit = 10 Then
                                intCheckOutcome = 0
                            Else
                                intCheckOutcome = intCheckRound - intCheckDigit
                            End If
                        
                        'What to do if they don't match
                        If Int(Right(strVal, 1)) <> intCheckOutcome Then
                            ws1.Cells(r, col).Interior.ColorIndex = 6
                            intError_Total = intError_Total + 1
                            intError_Cell = intError_Cell + 1

                            lng_EndRow_val = tblVal_Ext.DataBodyRange.Rows.Count + 1
                                With ws3
                                    .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Field", LookAt:=xlWhole).Column).Value = val
                                    .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Cell Address", LookAt:=xlWhole).Column).Value = ws1.Cells(r, col).Address
                                    .Cells(lng_EndRow_val + 1, tblVal_Ext.HeaderRowRange.Cells.Find("Error Message", LookAt:=xlWhole).Column).Value = "UPC Check Digit: Expected " & intCheckOutcome
                                End With
                        End If
                    End If
                    
                    'No Error Fount
                    If intError_Cell = 0 Then ws1.Cells(r, col).Interior.ColorIndex = xlNone
                    
                    ''''Jump to next VAL:  if that field/category combo was found, it can't be found again so don't need to scan the rest of the table
                    '''GoTo NextVal
                    
                End If
            Next r
        
        End If
        
    Next tblRow_Int
    
NextVal:
Next val

Debug.Print "Ran in " & Round(Timer - StartTime, 2) & " seconds"

Exit_Validation:
ws2.Visible = xlSheetVeryHidden

Application.ScreenUpdating = True
Application.Calculation = xlCalculationAutomatic
Application.EnableEvents = True
Application.DisplayStatusBar = True


If intError_Total = 0 Then
    MsgBox "CONGRATS!  No Validation Errors Found!!!", vbOKOnly, "Validation Check"
Else
    MsgBox "Total Validation Errors Found:  " & intError_Total & vbCrLf & vbCrLf & "Please review the highlighted cells to resolve.  For a detailed breakout, reference the Validation Recap tab.", vbOKOnly, "Validation Check"
End If

End Sub



