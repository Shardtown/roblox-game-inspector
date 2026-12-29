-- Deliberately broken example. Do not copy this code into a game.
local door = workspace.Door

while true do
	door.Touched:Connect(function()
		door.Transparency = 0.5
	end)
	wait(1)
end
