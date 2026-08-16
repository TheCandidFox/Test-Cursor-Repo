Attribute VB_Name = "General"
Sub Change_CategoryPage()

Dim Sh As Worksheet
    
'Hide all of your sheets except for the ones that matter
    For Each Sh In Sheets
        If Left(Sh.CodeName, 4) = "Show" Or Sh.Name = Range("rngSubCategory").Value Then
            Sh.Visible = xlSheetVisible
        Else
            Sh.Visible = xlSheetVeryHidden
        End If
    Next Sh
    
'Activate your selected category
    Worksheets(Range("rngSubCategory").Value).Activate
    
End Sub

Sub LoadCategory(CategoryName As String)
'KEEP 1
    HideAllSheets (True)
    worksheetexists = Evaluate("ISREF('" & CategoryName & "'!A1)")
    If Not worksheetexists Then
        MsgBox "Invalid Option"
    End If
    Worksheets(CategoryName).Visible = xlSheetVisible
    Worksheets(CategoryName).Activate
    updateCustomDocumentProperty "Category", CategoryName, msoPropertyTypeString
End Sub

Sub ProtectSheet(SheetName As String)
    Worksheets(SheetName).Protect "woofwoof", True
End Sub

Sub HideAllSheets(Hide As Boolean)
'KEEP 2
Worksheets("Select Sheet & Instructions").Activate
Dim Sh As Worksheet
For Each Sh In Sheets
    If Hide And Not StrComp(Sh.Name, "Select Sheet & Instructions", vbTextCompare) = 0 Then
        Sh.Visible = xlSheetVeryHidden
    Else
        Sh.Visible = xlSheetVisible
    End If
Next Sh
Worksheets("Select Sheet & Instructions").Visible = xlSheetVisible
End Sub

Sub UnHideAllSheets()
HideAllSheets (False)
End Sub

Public Sub updateCustomDocumentProperty(strPropertyName As String, _
    varValue As Variant, docType As Office.MsoDocProperties)
'KEEP 3

    On Error Resume Next
    ActiveWorkbook.CustomDocumentProperties(strPropertyName).Value = varValue
    If Err.Number > 0 Then
        ActiveWorkbook.CustomDocumentProperties.Add _
            Name:=strPropertyName, _
            LinkToContent:=False, _
            Type:=docType, _
            Value:=varValue
    End If
End Sub

Sub UpdateCategory(ByVal Target As Range)
    If Target.Address = "$I$15" Then
        updateCustomDocumentProperty "Category", Target.Value, msoPropertyTypeString
    End If
End Sub

Sub Remove_CondFormatting()
'Used to remove all conditional formatting from the workbook
'Data validation formatting is handled within the Validation module so no longer needed conditionally

Dim ws As Worksheet

Application.ScreenUpdating = False
    For Each ws In ThisWorkbook.Worksheets
        ws.Cells.FormatConditions.Delete
    Next ws
Application.ScreenUpdating = True
    
End Sub



